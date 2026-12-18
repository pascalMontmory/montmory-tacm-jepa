# AB-10 et AB-11 · Quand l'auditeur doit-il demander une nouvelle observation ?

**Résultat du 18 décembre 2026.** Autoriser l'abstention ne protège pas
automatiquement contre les dépendances hors calibration. Un second modèle
montre comment la possibilité de revoir le même contexte peut changer
radicalement ce que l'audit permet de conclure. Les deux modèles sont
distincts. Aucun entraînement de réseau, test robotique ou gain JEPA mesuré.

## AB-10 · Décision à trois issues

[Protocole](protocol.md) · [Scores](scores.csv) · [Décisions](decisions.csv) ·
[Intervalles](summary.csv) · [Contrôle indépendant](review10.md)

Le modèle nul P0 n'a aucun signal. Dans P1 à P4, Y est la parité bruitée
des p premiers signes. Dans P5, le signe d'une coordonnée gaussienne fournit
le cinquième facteur. Les six tâches partagent exactement les observations
latentes d'une même graine. Deux tests séparés rejettent le modèle nul
ou la famille utile. Si les deux tests se contredisent ou qu'aucun ne tranche,
l'audit s'abstient. Un verdict de défaut reste relatif à la famille spécifiée.

Pour d=16, g le produit scalaire et v le produit des normes au carré, H4
ajoute g⁴−0,3g²v+v²/120 aux trois noyaux harmoniques des ordres inférieurs.
Les sommes sur paires non ordonnées sont pondérées par les produits des
cibles et divisées par la racine de la somme des poids de noyau au carré.
Le maximum est calibré directement. H4 séquentiel observe des préfixes
de 128, 256, 512 étiquettes, en allouant 1 %, 1 %, 3 % de risque par sens.
Même graine pour les préfixes. Les économies simulées concernent les
étiquettes, sans mesure de coût réel.

| Monde et procédure | Étiquettes moyennes | Signal | Défaut | Indéterminé |
|---|---:|---:|---:|---:|
| P0, H4 fixe | 512 | 57 | 882 | 85 |
| P0, séquentiel | 470,5 | 40 | 827 | 157 |
| P4, H4 fixe | 512 | 922 | 42 | 60 |
| P4, séquentiel | 474,75 | 874 | 44 | 106 |
| P5, H4 fixe | 512 | 48 | 895 | 81 |
| P5, séquentiel | 476,875 | 33 | 816 | 175 |

1 024 lots par ligne. Le contrôle par rang de 5 % est marginal sur la
calibration, pour chaque monde couvert et procédure fixée. Il ne vaut ni
après sélection des seuls verdicts tranchés, ni à seuils réalisés fixés,
ni pour P5. Une lecture qui connaît les axes peut pourtant prédire Y sous P5
avec 89,32 % de réussite théorique en inversant la rotation puis en prenant
le produit des cinq signes. Les quatre premiers signes subissent chacun le
bruit gaussien, le dernier est observé sans perturbation supplémentaire.
Ainsi le problème n'est pas résolu en ajoutant simplement un ordre.

## AB-11 · Une limite quantitative de l'audit passif

[Hypothèses](paired.md) · [Probabilités rationnelles](paired.csv) ·
[Revue indépendante](review11.md) · [Borne affinée](refine.log)

Chaque exemple comporte un contexte K uniforme parmi M=2²⁴ valeurs et
un signe S équitable. Dans le monde utile, Y=S f(K)η avec f fixe, inconnue
et arbitraire, η indépendant de probabilité 0,9 de valoir +1. Dans le monde
nul Y est indépendant et uniforme. Un observateur connaissant f atteint
90 % dans le premier monde. La règle d'audit ne reçoit ni f ni exemple
auxiliaire. Sa contrainte est de déclarer un défaut avec probabilité au
plus 5 % pour **chaque** f utile. On mesure la probabilité de déclarer
correctement un défaut dans le monde nul, abstentions comprises au dénominateur.

**Argument.** Tirer une seule fonction uniformément pour toute l'expérience.
Sa probabilité moyenne de fausse alerte reste au plus 5 %. Conditionnellement
à des K distincts, le produit des vraisemblances mélangé vaut 2⁻ⁿ pour chaque
suite de réponses, comme sous le nul. Par couplage, la probabilité d'un
verdict de défaut sous le nul ne peut donc dépasser 5 % plus le risque
de répétition. Pour n=512, cette première borne est de 5,77671 %.

**Resserrement après revue.** Soient p₀ la probabilité de contextes distincts
et p₁ celle d'une seule paire répétée. Par dénombrement,
p₀=∏ᵢ₌₀ⁿ⁻¹(1−i/M), p₁=p₀ n(n−1)/(2(M−n+1)). Conditionnellement à une
seule répétition, les réponses recodées SY de la paire coïncident avec
probabilité 0,82 contre 0,50. Par symétrie des deux signes, la distance
en variation totale vaut 0,32. Les autres réponses sont indépendantes.
En majorant la distance restante par 1, le plafond passif est donc
0,05+0,32p₁+(1−p₀−p₁), **au plus 5,2506 %**. Ce raisonnement est analytique.
Le script refine.py vérifie le calcul numérique en fractions exactes.

**Intervention.** Répéter K avec S opposé et des bruits indépendants donne
des réponses opposées avec probabilité 0,82 dans le monde utile contre
0,50 sous le nul. Un simple comptage binomial suffit. Il suffit aussi
de répéter K et de comparer SY si les signes sont connus. Les seuils
choisis séparément par budget réservent les deux rejets simultanés
à l'abstention, ce qui explique la non-monotonie des taux de décision.

| Paires | Étiquettes | Défaut correct sous le nul | Signal correct si f stable |
|---:|---:|---:|---:|
| 16 | 32 | 77,28 % | 85,42 % |
| 32 | 64 | 97,49 % | 95,06 % |
| 64 | 128 | 97,00 % | 96,93 % |
| 256 | 512 | 95,43 % | 95,22 % |

À 512 étiquettes et même plafond de fausse alerte de 5 %, l'écart de
détection est d'au moins 90,18 points dans ce modèle. Il vient de l'accès
à des contextes répétés. Les coûts d'intervention restent inconnus. Si
la fonction est retirée indépendamment et uniformément à chaque réponse,
la loi redevient celle du nul. Cette défaillance particulière ne caractérise
pas toutes les dérives. Il ne s'agit ni d'un gain du PRNG ni d'une preuve
de supériorité d'une méthode markovienne.

## Formalisation et reproduction

- [Decisions.lean](Decisions.lean) vérifie les implications logiques et
  l'addition des trois budgets sous bornes supposées.
- [Mixture.lean](Mixture.lean) démontre la factorisation sur des clés
  distinctes par une involution qui retourne un signe à la fois.
- [Collision.lean](Collision.lean) vérifie la moyenne des risques, le
  transfert sous couplage supposé, une borne numérique par union et 0,82.
  La construction globale du couplage, la loi des répétitions et le
  resserrement par variation totale restent des arguments sur papier.

Lean 4.8.0, mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac.
Compiler chaque fichier via lake env lean avec chemin absolu depuis le projet
mathlib compilé. Pour contrôler les tables publiées, lancer python3 check10.py
dans le dossier. Pour tout régénérer, depuis la racine, dans l'environnement
Python du dépôt, préférer une copie de travail.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
work=$(mktemp -d)
cp experiments/world_ab10/*.py "$work/"
cd "$work"
for script in run analyze check10 paired refine; do
  python "$script.py" || exit 1
done
```
