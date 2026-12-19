# LM-15 · Peut-on alléger les MLP et la rétropropagation ?

Aucune des quatre variantes testées ne respecte le seuil de 1 % d'erreur
relative de gradient sur SmolLM2-135M. Les moments d'activation aident
à sélectionner les canaux. Le gel de matrices entières conserve la perte
à poids fixes mais modifie fortement le gradient.

## Deux expériences à coût fixé

[Protocole](protocol.md) · [Sélections figées avant test](results/plan.json) ·
[Résultats par tenseur](results/gradients.csv). Les 30 MLP utilisent 1 536
canaux chacun. Une fenêtre de 512 tokens par livre de LM-08 pour chaque
étape, décalages 1 536 pour la calibration et 2 560 pour le test.
Entropie croisée sur les 128 dernières positions avec cible décalée de 1.
Le gradient de référence couvre les 134 515 008 paramètres en float32.

| Variante | Produits MLP évités | Écart absolu de perte en nats par token | Erreur relative L2 du gradient |
|---|---:|---:|---:|
| Retrait par norme de colonne | 6,25 % | 5,985 à 8,149 | 1 409 à 3 590 % |
| Retrait par second moment | 6,25 % | 0,00172 à 0,08756 | 39,34 à 71,76 % |
| Gel des poids de trois MLP | 3,33 % | 0 | 7,32 à 9,39 % |
| Gel de neuf matrices sélectionnées | 3,33 % | 0 | 6,92 à 8,86 % |

Les intervalles donnent les extrêmes des quatre passages de test.
Les comptes concernent les trois projections des MLP. Chaque projection
dense coûte un produit avant et deux produits arrière de même volume
(entrée et poids). Le gel économise uniquement celui des poids.
Le retrait de canaux réduit les trois produits. Les copies, indexations,
fonctions d'activation et coûts hors MLP sont exclus. Les seuils de
[chronométrage](protocol.md) échouent. Aucun gain de temps ni effet après
mise à jour des poids n'a été mesuré.

### Retirer des canaux

[Mesures de calibration](results/channels.csv). Pour chaque couche, on
retire les 96 plus faibles scores, conjointement dans gate, up et down.
Le score par moments combine l'activation SwiGLU z et la colonne w de down.

$$
\mathbb E\Vert wz\Vert^2 = \Vert w\Vert^2
\left(\mathrm{Var}(z)+(\mathbb E z)^2\right).
$$

[Budget.lean](Budget.lean) applique directement
[PRNG.MomentReduction](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/MomentReduction.lean).
L'égalité décrit un seul canal à entrée fixée. Pour plusieurs canaux, les
termes croisés interviennent. Les entrées des couches suivantes changent
aussi. [compare.py](compare.py) utilise des matrices réduites et autograd
replace les gradients dans les dimensions d'origine, avec zéro aux indices retirés.

### Geler les gradients de poids

L'énergie désigne la somme des carrés des coordonnées. Pour une sélection
fixe, l'erreur quadratique du gradient est la somme des énergies des
tenseurs gelés. Sur ces essais, le contrôle vérifie que tous les autres
gradients sont inchangés. Pour un nombre fixé de matrices de même taille,
prendre les plus faibles énergies est optimal pour cette erreur. Les
théorèmes `frozen_error` et `cheapest` formalisent ces deux étapes
([compilation](lean.log)). Le choix opérationnel repose sur les
[gradients de calibration](results/calibration.csv).

Même en choisissant après coup les neuf matrices les moins énergétiques
de chaque passage de test, l'erreur va de 6,75 % à 8,33 %. Sur chaque
passage, geler une seule des 90 matrices MLP dépasse déjà 1 %.

## Diagnostic supplémentaire par canal

![Courbe de l'erreur selon le budget de gel](curve.svg)

[Protocole complémentaire](followup.md). Un canal regroupe deux lignes
et une colonne, soit 1 728 coordonnées distinctes. Le classement calibré
autorise 304 canaux sur 46 080 à 1 % d'erreur. Sur quatre autres fenêtres
commençant à 3 584, deux dépassent le seuil. Le scénario idéal choisit
les canaux après calcul des gradients du passage lui-même.

| Livre | Erreur avec les 304 canaux fixés | Nombre maximal idéal à 1 % | Économie idéale sur les produits MLP |
|---|---:|---:|---:|
| 1342 | 1,215 % | 691 | 0,500 % |
| 1661 | 1,356 % | 463 | 0,335 % |
| 13951 | 0,984 % | 738 | 0,534 % |
| 13846 | 0,871 % | 834 | 0,603 % |

Les [énergies](results/fine.npy) sont mesurées sur gradients denses.
Ce fichier contient huit lignes, quatre par phase dans l'ordre du tableau,
avec l'énergie totale puis 30 × 1 536 énergies par canal. Le [calcul](curve.py)
simule la mise à zéro des gradients concernés. Le plafond vaut uniquement
pour ce type de masque et cette métrique, sur ces fenêtres des mêmes livres.
Une erreur de gradient ponctuelle ne prédit pas la convergence à long terme.

## Reproduction depuis ce dossier

Reprendre les dépendances et poids de LM-07, les quatre livres de LM-08,
Lean 4.8.0 et Mathlib construite dans la bibliothèque sœur.
Le dernier argument du rejeu doit être un dossier neuf.

```bash
python check.py results
python curve.py results --check
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm07-model /tmp/lm08-books /tmp/lm15-new
```
