# LM-14 · Le partage des valeurs préserve-t-il les gradients ?

Sur les quatre nouveaux passages, les deux têtes de [LM-13](../lm13/)
passent les seuils de perte et de gradient. L'extension simultanée à
35 têtes dans 17 blocs échoue sur chaque passage. Le gain potentiel de
la variante qui passe reste faible à l'échelle du modèle.

![Carte du partage par paires](map.svg)

## Sélection avant le test

[Protocole](protocol.md) · [Mesures locales](results/map.csv) ·
[Carte figée](results/plan.json). Chaque colonne représente un bloc de
1 à 30, chaque ligne une tête de 0 à 8. Dans les fichiers, les blocs
sont indexés de 0 à 29. L'essai local sur les 512 premiers tokens des
quatre segments LM-08 garde les entrées denses de chaque bloc.
Pour les requêtes 384 à 511, on partage par paire la moyenne des valeurs
du préfixe 1 à 352, pondérée par l'attention de la première requête.
Chaque requête conserve sa masse exacte et traite le reste séparément.

[La sélection](schedule.py) maximise par bloc le nombre de têtes sous les
seuils locaux de 5 % par tête et 1 % sur les sorties concaténées avant
projection. Les dix premiers blocs ne fournissent aucune tête éligible.
La carte est [enregistrée avant le test](https://github.com/pascalMontmory/montmory-tacm-jepa/commit/344c5b3).
Les deux configurations utilisent des regroupements différents au dernier
bloc. LM-13 groupe par 2 et 4, la carte par 2 et 2.

## Gradients sur les 134 515 008 paramètres

Les séquences de test commencent au token 1024 de chaque segment.
Elles proviennent des mêmes livres et sont disjointes des fenêtres utilisées
dans LM-13. Les 128 dernières positions prédisent le token suivant.
On mesure à poids fixes la différence de perte moyenne en nats par token
(variante moins dense) et la norme L2 de l'écart de gradient divisée par
celle du gradient dense, sur les 272 tenseurs réunis.

| Livre | Δ perte LM-13 | Gradient LM-13 | Δ perte cumul | Gradient cumul |
|---|---:|---:|---:|---:|
| 1342 | −0,000064 | 0,110 % | +0,000255 | 1,342 % |
| 1661 | −0,000081 | 0,152 % | +0,001433 | 0,918 % |
| 13951 | +0,000309 | 0,178 % | +0,002562 | 1,833 % |
| 13846 | +0,000098 | 0,193 % | +0,001675 | 3,024 % |

Seuils par passage, écart absolu de perte ≤ 0,001 et erreur de gradient
≤ 1 %. Le contrôle avec groupes de taille 1 passe les seuils plus stricts
de 10⁻⁵ et 10⁻⁴ en fraction. [Gradients par tenseur](results/gradients.csv).
Dans le cumul, la matrice commune aux embeddings et à la tête de sortie
est le premier contributeur individuel à l'erreur quadratique sur les
quatre passages. Sa part varie de 5,00 % à 11,65 %. Ce diagnostic ajouté
après mesure décrit la répartition des écarts sans identifier leur cause.

## Ce que montre Lean

[Gradient.lean](Gradient.lean) vérifie un mécanisme local de rétropropagation.
À masses a et b fixées, une variation du premier représentant affecte une
seule sortie dans le calcul dense et deux sorties après partage. Si u et v
sont les dérivées reçues en amont, on obtient

$$
g_{\rm dense}=ua,\qquad g_{\rm partagé}=ua+vb.
$$

Les deux calculs scalaires peuvent coïncider au point étudié et avoir
des dérivées différentes. Ce résultat complète la décomposition de
[LM-13](../lm13/Shared.lean). Il ne borne pas le gradient complet du
Transformer, où les masses dépendent elles aussi des poids.
[Journal Lean](lean.log).

## Quel coût peut-on éviter ?

Sur les 30 blocs et 512 positions, le dénominateur commun est
30 × 9 × 2 × 512 × 513 / 2 produits de dimension 64 pour QK et AV.
LM-13 évite 352 × 160 produits, soit **0,079 %**. Les 5,45 % de LM-13
se rapportaient aux seules 128 requêtes étudiées dans le dernier bloc.
Le cumul évite 35 × 352 × 64 produits, soit **1,112 %**. Le calcul des
masses, les normalisations et les regroupements ont aussi un coût.
Ces comptes théoriques portent sur les paires visibles. Le code de mesure
utilise aussi des matrices masquées. Aucun temps gagné ni effet sur la
convergence n'est établi.

## Reproduction depuis ce dossier

[Passage avant](measure.py) et [comparaisons de gradients](gradients.py)
sur CPU float32, sans cache ni dropout. Le témoin dense utilise le même
chemin de calcul que les variantes. Sur les fenêtres de sélection, l'écart
absolu maximal de ses états finaux avec le modèle Transformers est inférieur
à 0,00006. Les gradients sont comparés au témoin dense interne.

Reprendre les dépendances et poids de LM-07, les fichiers de LM-08,
Lean 4.8.0 et Mathlib construite dans la bibliothèque sœur.
Le dernier argument du rejeu doit être un nouveau dossier.

```bash
python check.py results
python plot.py results --check
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm07-model /tmp/lm08-books /tmp/lm14-new
```
