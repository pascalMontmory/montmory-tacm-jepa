# LM-24 · Ajustement des 134 515 008 paramètres de SmolLM2

**Le contrôle de gradient n'améliore pas de manière reproductible la
perte réservée après douze mises à jour.** Il gagne deux paires sur quatre.
Le surcoût médian mesuré est de 4,04 %. La réduction de variance à poids
fixes de [LM-22](../lm22/) ne suffit donc pas à établir un avantage
d'apprentissage dans cet essai court.

## Ce qui a été entraîné

[Protocole avant mesure](protocol.md) · [Code](tune.py) · [Résultats bruts](results.csv).
Huit ajustements de douze pas SGD, soit 96 mises à jour. Tous les paramètres
sont entraînables. Le mode évaluation de PyTorch désactive les comportements
aléatoires sans désactiver la différentiation. Chaque bras repart des poids
LM-07. Un lot contient une fenêtre de 64 cibles, tirée avec remise parmi
32 fenêtres réparties entre quatre livres LM-08. Chaque évaluation utilise
huit autres fenêtres, deux par livre. On mesure la perte moyenne en nats
par token aux pas 0, 6 et 12, sans utiliser les cibles réservées pour
la correction.

Les deux bras d'une paire reçoivent les mêmes lots. Le témoin utilise
SGD sans élan ni pénalité au taux 0,0001 de LM-09. L'autre bras ajoute
à la matrice partagée la correction de gradient de LM-21, coefficient
0,66 fixé à partir des deux populations pilotes. La moyenne des états
est initialisée sur des fenêtres distinctes puis actualisée après chaque
gradient avec un poids de 0,1. Le code contrôle la présence des gradients
des 272 tenseurs, leur finitude au premier pas et la première mise à jour
de la matrice liée. Les poids entraînés n'ont pas été enregistrés.

## Perte sur texte réservé après douze pas

| Passage | Graine | Initiale | SGD dense | SGD corrigé | Gain du contrôle |
|---|---:|---:|---:|---:|---:|
| 1 | 1101 | 3,315012 | 3,307662 | 3,307568 | +0,000094 |
| 1 | 1102 | 3,315012 | 3,315497 | 3,315411 | +0,000086 |
| 2 | 1201 | 3,509876 | 3,505112 | 3,505160 | −0,000048 |
| 2 | 1202 | 3,509876 | 3,504130 | 3,504198 | −0,000067 |

Le gain compare les deux bras ajustés. Avec la graine 1102, le contrôle
fait légèrement mieux que SGD dense, mais les deux bras font moins bien
que le modèle initial. Les gains moyens des passages sont +0,000090 et
−0,000057 nat par token, sous le seuil de +0,001 dans chaque passage.
Le critère exigeait aussi trois gains sur quatre et un surcoût maximal de
10 %. Temps muraux CPU à quatre threads hors chargement, validation et
vérification de la première mise à jour. L'ordre est alterné sur machine
partagée avec d'autres calculs. La petite taille du test, le faible taux
d'apprentissage et l'horizon court limitent la conclusion.

## Ce que démontre Lean

[Update.lean](Update.lean) · [Compilation](lean.log). À histoire fixée,
pour une coordonnée de poids θ, un taux η et un gradient aléatoire G,
la mise à jour SGD θ − ηG a pour variance η² fois la variance de G.
Le centrage de LM-21 conserve l'espérance de la prochaine mise à jour,
et l'écart de variance entre mises à jour est multiplié par η².
Après un pas les modèles peuvent diverger. Ces identités ne démontrent
pas de gain de perte ni de convergence à plusieurs pas.

## Reproduction depuis ce dossier

PyTorch CPU 2.7.1, dépendances et checkpoint LM-07, livres vérifiés de
LM-08, Lean 4.8.0 et Mathlib dans la bibliothèque sœur. Choisir un fichier
de sortie neuf.

```bash
python check.py results.csv
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm08-books /tmp/lm07-model /tmp/lm24-new.csv
```
