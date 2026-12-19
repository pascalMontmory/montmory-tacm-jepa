# LM-09 · Réduire le coût de la tête de sortie pendant l'entraînement

[Protocole avant mesure](protocol.md) · [Ordre inverse](repeat.md) ·
[Implémentation PyTorch](head.py) · [Preuves Lean](Head.lean) ·
[Gradients](results/gradients.csv).

## Résultat du 19 décembre 2026

**Retenir la sélection des lignes supervisées pour le masque de réponse
testé.** La durée médiane du pas SGD complet baisse de 14,1 % puis de
17,1 % en ordre inverse. Le pic mémoire du processus augmente de 2,1 %
puis de 2,5 %. Le calcul par blocs accélère aussi ce cas sans démontrer
une réduction de mémoire de 5 % dans les deux séries.

| Cibles sur 512 | Calcul | Durée 1 (s) | Durée 2 (s) | Pic 1 (Mio) | Pic 2 (Mio) |
|---:|---|---:|---:|---:|---:|
| 128 | Dense | 2,335 | 2,381 | 2 370 | 2 416 |
| 128 | Sélection | 2,005 | 1,974 | 2 420 | 2 476 |
| 128 | Blocs | 2,034 | 2,021 | 2 245 | 2 360 |
| 512 | Dense | 2,368 | 2,393 | 2 452 | 2 398 |
| 512 | Blocs | 2,258 | 2,280 | 2 274 | 2 298 |

[Première série](results/steps.csv) et [ordre inverse](results/reverse.csv).
En supervision complète le gain de temps atteint 4,65 % puis 4,70 %,
et le pic RSS baisse de 7,26 % puis 4,13 %. Aucun des deux ne satisfait
le seuil de 5 % dans les deux séries. L'économie théorique sur les
tenseurs ne se traduit pas mécaniquement en baisse du pic RSS.

Au premier lot, à paramètres identiques, la perte est identique en
float32 et l'erreur relative globale de gradient vaut zéro pour la
sélection. Elle vaut 5,64 × 10⁻⁷ et 5,35 × 10⁻⁷ pour les blocs avec
128 et 512 cibles respectivement. Les 272 tenseurs de paramètres sont
contrôlés, y compris la matrice partagée. Sur six pas, l'écart maximal
entre pertes d'entraînement et référence correspondante reste inférieur
à 4,8 × 10⁻⁷. Un test par différences finies vérifie aussi la variante
par blocs sur un petit exemple.

Chaque combinaison repart du même checkpoint dans un processus neuf.
Les six séquences sont extraites du milieu du texte 1342 de LM-08.
Le premier pas sert de chauffe et les cinq suivants donnent la médiane.
Les durées incluent remise à zéro, passe avant, rétropropagation et
mise à jour SGD à 0,0001. Le pic RSS Linux inclut le chargement du
modèle. CPU partagé, quatre threads PyTorch, un exemple par pas.
Une compilation Lean à priorité réduite a aussi tourné pendant une partie
de la seconde série. Les deux séries utilisent les mêmes données.
Ces mesures ne prédisent ni la convergence, ni la qualité finale,
ni les gains sur GPU ou avec une tête déjà optimisée.

## Travail évité

On reprend le modèle de [LM-07](../lm07/) et une séquence de [LM-08](../lm08/).
Les 134 515 008 paramètres de SmolLM2-135M participent cette fois à
l'entraînement. Le modèle lit 512 positions et reçoit une nouvelle mise
à jour après chaque séquence. Deux masques distincts sont évalués séparément.

- Masque de réponse simulé. Seules les 128 dernières cibles contribuent
  à la perte. Les 384 premières positions restent dans l'attention et
  continuent à recevoir des gradients par le contexte.
- Supervision complète. Toutes les cibles comptent. Seul le calcul par
  blocs peut réduire la taille des tenseurs intermédiaires de la tête.

La référence projette les 512 états sur les 49 152 tokens puis appelle
l'entropie croisée PyTorch avec ignore_index = −100. La sélection seule
projette directement les états aux indices supervisés. Avec 128 cibles
sur 512, cela évite 18 874 368 scores, soit 72 Mio par matrice de scores
float32. Ce décompte ne donne pas le pic mémoire du processus.

La variante par blocs prend jusqu'à 128 positions supervisées à la fois
et conserve tout le vocabulaire. Elle calcule le gradient de la tête
pendant la passe avant, accumule le gradient des poids et renvoie celui
des états lors de la rétropropagation. La matrice de sortie sert aussi
à l'embedding. PyTorch additionne les contributions des deux chemins.

## Ce que vérifie Lean

[Head.lean](Head.lean) utilise la révision 1844b10 de
[PRNG.LawOperations](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/LawOperations.lean)
et Mathlib. [Compilation et audit des axiomes](lean.log).

1. `gather_rows` applique `expectation_map` à la liste compacte des indices.
   La loi uniforme sur les positions supervisées induit une masse nulle
   ailleurs. L'égalité vaut pour la perte comme pour une coordonnée de sa
   dérivée, à masque fixé.
2. `split_loss` justifie la somme de deux blocs disjoints divisée par
   l'effectif total. Une moyenne non pondérée de blocs de tailles différentes
   changerait l'objectif.
3. `cross_entropy_derivative` dérive log-somme-exp moins le score cible pour
   des scores différentiables dépendant d'un paramètre commun.
4. `softmax_delta` réécrit cette dérivée avec les coefficients utilisés par
   le code, probabilité prédite moins indicatrice de la cible.
5. `logits_saved` contrôle les 75 497 472 octets de scores évités.

Les identités portent sur les réels. Le lien avec les produits matriciels
PyTorch et l'accumulation dans le poids partagé est testé numériquement.
Ces techniques ne font pas l'objet d'une revendication de nouveauté.

## Utilisation

Le code attend des cibles déjà décalées, un vocabulaire complet, une tête
linéaire sans biais et au moins une cible active. Il calcule la perte
moyenne sans lissage et sans pondération par classe. La variante par blocs
est réservée à la dérivation du premier ordre. Le banc utilise float32,
sans précision mixte, sur CPU.

```python
from experiments.lm09.head import objective

# input_ids et labels ont la même forme. labels contient -100 aux positions ignorées.
hidden = model.model(input_ids, use_cache=False).last_hidden_state
loss = objective(hidden, model.lm_head.weight, labels, mode="select")
loss.backward()
```

Le mode `block` remplace `select` pour activer le calcul par blocs.
Les paramètres doivent avoir leurs gradients activés. Le script
[bench.py](bench.py) montre la mise à jour complète avec SGD.

## Reproduction

Depuis ce dossier, le contrôle des CSV publiés utilise Python 3.11.2
et les [dépendances CPU du dépôt](../../requirements.txt). Le script
Lean attend la révision indiquée plus haut avec Mathlib compilée et
Lean 4.8.0 dans le PATH.

```bash
python check.py results
bash verify.sh ../../../lean-verified-research/lean
```

Le rejeu intégral reprend le modèle et le fichier 1342.txt des essais
précédents. Si ces fichiers sont déjà disponibles, réutiliser leurs
chemins. Sinon, les commandes suivantes les préparent dans des dossiers
neufs. Aucune mise à jour des poids n'est enregistrée sur disque.

```bash
python -m pip install -r ../lm07/requirements.txt
(cd ../lm07 && bash fetch.sh /tmp/lm09-model)
curl -fsSL https://www.gutenberg.org/cache/epub/1342/pg1342.txt -o /tmp/lm09-1342.txt
bash replay.sh /tmp/lm09-model /tmp/lm09-1342.txt /tmp/lm09-replay
```

[Contrôle des gradients](gradients.py) sur le premier lot à paramètres
fixes, hors processus chronométrés. [Tests et statistiques](check.py)
avec masques irréguliers, bloc final incomplet, facteur amont différent
de un et deux précisions. Les seuils de vitesse et de mémoire servent à
interpréter les mesures. Un rejeu sur une autre machine peut donner des
durées très différentes.
