# AB-04 à AB-07 · Information utile sous bruit et changement de repère

**Résultat du 18 décembre 2026.** Sur 2 048 lots neufs du monde simulé,
le maximum de deux moments croisés détecte 1 015 pertes d'information E3m.
Le meilleur des quatre comparateurs préfixés en détecte 392. Le gain est
de 30,42 points. La borne basse simultanée est de 26,71 points. Malgré
ce gain le diagnostic manque 1 033 lots. On ne peut pas conclure qu'une
représentation est fiable parce qu'aucune alerte n'est déclenchée.

## Quelle tâche est auditée ?

Même [monde AB](../world_ab/README.md). A et B ont chacun deux signes
indépendants. Y est le premier signe de B deux pas plus tard, égal au signe
actuel avec probabilité 0,9. On tire un instant par épisode. Les sondes
voient seulement la représentation bruitée Z et la cible Y. La question
concerne la présence d'information sur cette tâche précise. Les encodeurs
sont fixés. Il ne s'agit pas d'entraîner JEPA ou de mesurer SIGReg.

E3 encode (2A+B)/√5. Le témoin E3m remplace B par un tirage indépendant
de même loi. Les deux codes présentent exactement les mêmes statistiques
marginales à l'instant observé. E1 conserve A. E4 masque le signe de B par
un signe indépendant. E2, E3, E3u, E3r et EX contiennent de l'information
utile. EX code (A₁,A₁ B₁). La corrélation linéaire de EX avec Y est nulle,
mais le produit des coordonnées avant bruit restitue B₁.
L'ajout de bruit dégrade la prédiction même pour les codes dits utiles.

## Ce qui a échoué

- [AB-04](protocol.md) abandonne les fréquences connues du pilote. Avec 128
  étiquettes et σ=0,35, le noyau gaussien normalisé détecte 490/512 cas E3m
  en dimension 2. Après ajout de 14 coordonnées gaussiennes indépendantes,
  ce nombre tombe à 53/512. [Synthèse](summary.csv)
- [AB-05](extension.md) teste la dépendance au repère. Le maximum gaussien
  par axe détecte 475/512 cas avant rotation et 33/512 après. La rotation QR
  est tirée par lot et partagée entre observations et encodeurs. Elle conserve
  les distances. [Relecture indépendante](review.md)
- [AB-06](invariant.md) teste le produit scalaire et son carré sur toutes les
  paires distinctes. La statistique linéaire alerte à tort sur 367/512 lots
  EX quand EX ne figure pas dans la calibration. Avec EX dans la calibration,
  elle ne détecte que 21/512 E3m. Le maximum des deux moments en détecte
  294/512. Cette exploration a servi à choisir le candidat.
  [Synthèse](invariant_summary.csv)

## AB-07 · Validation ciblée

[Protocole fixé avant tirage](validation.md) · [Données](validation.csv) ·
[Résultats et bornes](report.log) · [Contrôles numériques](verification.log) · [Revue indépendante](review07.md)

128 exemples par lot, σ=0,35 sur les deux premières coordonnées, 14 autres
coordonnées indépendantes N(0,1), puis rotation commune. Pour chaque lot,
Uₚ est la moyenne des YᵢYⱼ⟨Zᵢ,Zⱼ⟩ᵖ sur i≠j. Le candidat prend max(U₁,U₂/8).
Les directions n'interviennent que par leurs produits scalaires, donc une
rotation commune n'affecte pas le score. Les moments sont calculables via
les sommes des vecteurs et matrices pondérés en retirant les diagonales.
Chacun estime le carré de la norme de E[YZ] ou E[YZZᵀ] par indépendance
des épisodes. Le maximum est une statistique de test, sans garantie
d'estimation sans biais. Les moments d'ordre supérieur peuvent rester invisibles.

| Méthode | E3m détectés | Taux | Plus fort taux de fausses alertes observé parmi les 5 codes utiles |
|---|---:|---:|---:|
| Maximum des moments | 1 015 | 49,56 % | 4,35 % |
| Moment du noyau polynomial | 392 | 19,14 % | 4,00 % |
| Ridge quadratique | 292 | 14,26 % | 4,44 % |
| 5 voisins | 282 | 13,77 % | 3,71 % |
| Ridge linéaire | 94 | 4,59 % | 4,54 % |

Chaque méthode utilise les mêmes 128 étiquettes. Les sondes de classification
sont ajustées sur une moitié et évaluées sur l'autre dans les deux sens.
Les statistiques de moments utilisent toutes les paires hors diagonale.
Les temps de calcul ne sont pas appariés. Le noyau polynomial est fixé à
(1+⟨x,y⟩/16)². Son moment comprend aussi un terme constant en Z.
Ces comparateurs ne couvrent pas les autres pondérations ni tous les noyaux.

Seuils distincts par méthode sur 1 999 lots par code utile, minimum des
70ᵉˢ scores de chaque code, soit 3,5 % nominaux au maximum par code sous
échangeabilité. Un départage aléatoire commun règle les ex æquo.
Les 2 048 lots de test par code utilisent de nouvelles graines. Les intervalles
binomiaux unilatéraux de Clopper–Pearson appliquent Bonferroni à 13 proportions,
avec risque familial de 5 % conditionnel à la calibration. La plus grande
borne haute de fausse alerte du candidat atteint 5,69 % (limite 6 %).
Pour chaque comparaison, soustraire la borne haute des discordances négatives
à la borne basse des positives. Les quatre bornes dépassent 10 points.
Cela vérifie le critère statistique d'AB-07 à budget d'étiquettes fixé.
Aucun résultat sur la qualité sémantique ou la vitesse d'un réseau appris.

## Mathématiques et limites

[Attenuation.lean](Attenuation.lean) vérifie la factorisation de la somme
pour une loi produit finie, l'annulation d'un facteur commun dans un rapport
et la valeur de (1/3)¹⁴. Pour deux nuisances indépendantes N(0,1), la
différence a variance 2. L'intégrale gaussienne de exp(−2 différence²)
vaut 1/3. Le noyau de largeur 0,5 non normalisé voit donc son espérance
multipliée par 1/4 782 969 avec 14 nuisances. L'intégrale continue n'est
pas formalisée. L'atténuation de l'espérance seule ne démontre aucune perte
de puissance. Les poids d'une ligne de noyau ne partagent pas en général
un facteur commun empirique. [Axiomes](lean.log)

## Reproduction

Utiliser Python 3.11 et les versions NumPy et SciPy de requirements.txt.
Les commandes écrivent leurs CSV. Travailler dans un dossier vide pour
préserver les observations initiales. Le validateur refuse d'écraser ses données.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
work=$(mktemp -d)
cp experiments/world_ab04/*.py "$work/"
cd "$work"
python run.py && python analyze.py
python rotate.py && python read_rotation.py
python check.py
python invariant.py
python validate.py && python report.py && python verify_validation.py
python check07.py
```

Le contrôle numérique recalcule les cinq scores sur 78 lots via les
caractéristiques explicites, la forme primale de ridge et un tri complet
des distances, sans rotation. Les observations sont régénérables depuis
les graines. Pour Lean 4.8.0, mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac,
utiliser lake env lean avec le chemin absolu du fichier depuis mathlib compilé.
