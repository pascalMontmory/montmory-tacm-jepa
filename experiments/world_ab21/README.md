# AB-21 · Faut-il réserver des étiquettes au diagnostic ?

[Protocole](protocol.md) · [Moyennes](summary.csv) · [Contrastes](paired.csv) · [Audit](audit.csv) · [Banques](banks.csv)

**English summary.** Holding out 16 of 64 training labels for detached
gradient alignment yielded 82.38% expected accuracy on unseen contexts,
versus 84.87% for direct supervision. The difference is inconclusive.
A later schedule control compared active and uniform sampling in four
waves. It did not isolate the effect of timing alone.

## Douze graines appariées, 72 entraînements

La tête prédit B₁ à deux pas, sans réajustement. On intègre les inversions
futures de 10 % sur 8192 entrées réservées au test, comme dans AB-20.
Les 16 contextes de diagnostic sont exclus des lots JEPA. Leurs cibles
guident les poids sans rétropropagation directe. Elles participent donc
à l'apprentissage et ne constituent pas un jeu de validation indépendant.

| Politique | Étiquettes apprises directement + diagnostic distinct | Précision |
|---|---:|---:|
| Simple, banque complète | 64 + 0 | 84,87 % |
| Simple, banque réduite | 48 + 0 | 81,93 % |
| Diagnostic séparé | 48 + 16 | 82,38 % |
| Diagnostic permuté | 48 + 16 | 79,26 % |
| Diagnostic sur les mêmes exemples | 48 + 0 | 82,90 % |
| Acquisition active, quatre vagues | 64 + 0 | 88,88 % |

Le diagnostic séparé perd 2,49 points face à la banque complète, IC
simultané [−9,04 ; +4,05]. Les quatre intervalles de Student ajustés par
Bonferroni incluent zéro. Le gain préspécifié à budget égal n'est pas
établi. Avec diagnostic séparé, les étiquettes inversées reçoivent un poids
moyen de 0,836 contre 1,018 pour les autres. L'effectif de Kish moyen
tombe à 33,98 sur 48. Les poids ne mesurent pas la norme des gradients.

## Un résultat exact limité

[Lean](Alignment.lean) · [Axiomes](lean.log). Pour p produits scalaires
positifs de somme P et q non positifs de somme N, la pondération normalisée
7 contre 1 donne (7P+N)/(7p+q) au lieu de (P+N)/(p+q). La différence a
pour numérateur 6(qP−pN) après réduction au même dénominateur. Elle est
positive si les deux groupes existent. Le produit moyen peut rester négatif,
par exemple avec +1 et −8. Cette propriété de la tête ne garantit ni la
descente après Adam ni une amélioration hors échantillon.

## Contrôle exploratoire du calendrier

[Décision](extension.md) · [Rejeu](schedule.py) · [Paires](schedule.csv).
À vagues identiques, l'actif atteint 88,88 % contre 87,26 % en uniforme,
soit +1,62 point [−0,57 ; +3,82], IC descriptif à 95 %. Les douze rejeux
actifs reproduisent les poids originaux. Les lignes du journal brut de
schedule.py alternent actif et uniforme avec le même nom interne active64.
Le CSV distingue les deux. La comparaison entre uniforme par vagues et
banque complète change les exemples et leurs dates. Elle ne démontre
donc aucun effet propre du calendrier.

## Reproduction

Environnement CPU du dépôt dans une copie, prérequis Lean d'AB-20.
Les fichiers inclus permettent de sauter run.py et schedule.py. Les
sondes secondaires des quatre bits sont ajustées après gel sur les 8192
états hors test. La revue indépendante couvre les 4452 premiers pas.
analyze.py vérifie les 21 600 pertes principales, les indices de banque,
les effectifs de Kish et les scores finaux depuis les poids avec NumPy.
check.py compare les dérivées analytiques à autograd sur 32 lots.

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash fetch.sh
D=experiments/world_ab21
python "$D/run.py"
python "$D/schedule.py"
python "$D/check.py"
python "$D/analyze.py"
bash "$D/lean.sh"
```
