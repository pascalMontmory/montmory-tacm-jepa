# MT-05 · Composer des opérations jamais vues ensemble

**21 décembre 2026.** Le modèle apprend à distinguer XY de YX alors
que chaque mot présenté à l’entraînement contient au plus un X ou un Y.
À la profondeur quatre, les 100 automates réussissent tous les tests.
Un contrôle complémentaire retrouve le même résultat avec 85 observations
choisies par automate. La structure de la tâche permet aussi une solution
directe, sans factorisation.

[Plan initial](protocol.md) · [Calcul](measure.py) · [Résultats](results.csv)
· [Contrôle exploratoire](audit.md) · [Code de contrôle](audit.py)

## Question et méthode

Chaque lettre transforme un état parmi cinq. L’automate part de zéro et
répond oui s’il y revient. Le modèle reçoit chaque mot et ce seul bit.
A parcourt les cinq états en boucle. B, X et Y sont des permutations
tirées par automate. Les permutations X et Y ne commutent pas.

Pour chaque préfixe et suffixe sur A et B, on demande la réponse à leur
concaténation, puis on intercale une seule lettre. La méthode spectrale
de [MT-03](../mt03/) estime une matrice par lettre dans une même base.
À l’inférence, XY applique successivement les matrices de X puis de Y.
Aucun exemple d’entraînement ne comporte les deux lettres ni deux
occurrences d’une lettre spéciale.

Chaque automate répond à 256 paires de mots de longueur 10 où seuls
XY et YX changent de place, puis à 1 024 mots de longueur 32 avec au
moins deux X et deux Y. Les automates partagent ces mots de test.
Une réussite complète exige les 1 536 bonnes réponses pour une tâche.

| Longueur maximale des préfixes et suffixes | Mots appris par tâche | Tâches parfaites | Paires sensibles réussies | Mots longs corrects |
|---|---:|---:|---:|---:|
| 2 | 161 | 21/100 | 28,45 % | 84,26 % |
| 3 | 705 | 86/100 | 85,29 % | 97,23 % |
| 4 | 2 945 | 100/100 | 100 % | 100 % |

Parmi les 25 600 paires, 8 308 changent de réponse avec l’ordre des
lettres. Il faut donner les deux réponses justes pour réussir une paire.
À la profondeur quatre, remplacer X et Y par leur matrice moyenne fait
tomber ce score à zéro. Plafonner le rang à trois donne 2,60 %. Sur les
mots longs, répondre systématiquement non réussit déjà 79,99 % des cas.

## Pourquoi 85 observations peuvent suffire

Le contrôle ajouté après ces mesures utilise uniquement les préfixes
et suffixes vide, A, AA, AAA et AAAA. Ils permettent d’atteindre chacun
des cinq états et de distinguer chacun par le nombre de A nécessaires
pour revenir à zéro. Après déduplication, cela donne dix mots formés
uniquement de A, et 25 mots pour chacune des lettres B, X et Y.

Avec cette sélection fondée sur le cycle connu, la méthode spectrale et
la lecture directe retrouvent toutes les transitions et réussissent tous
les tests sur les 100 tâches. La lecture directe repère le suffixe qui
ramène à zéro pour chaque préfixe et lettre. Ce résultat ne démontre
ni un avantage exclusif de la factorisation ni la capacité à choisir
seul les 85 mots.

Dans les trois séries principales, le rang cinq et la réussite complète
coïncident sur ces 300 cas. Chaque suffixe est une permutation et accepte
donc un seul état de départ. Le rang de la matrice des réponses vaut le
nombre d’états à la fois atteints par un préfixe et reconnus par un suffixe.
Le contrôle recalcule ce nombre indépendamment de la SVD.

## Ce qui reste indéterminé

Une règle alternative inverse la réponse lorsque X et Y sont présents
et que X apparaît le premier. Elle donne exactement les mêmes étiquettes
d’entraînement. Les deux règles divergent sur 763 mots de test sur 1 536.
Le modèle de profondeur quatre réussit alors seulement 50,33 % des réponses.
L’expérience démontre une généralisation quand chaque lettre garde son
effet propre. Les exemples séparés ne permettent pas de découvrir une
exception spécifique à leur combinaison.

## Vérification

Depuis ce dossier, `python3 check.py results.csv` recalcule les indicateurs
avec la bibliothèque standard. Avec NumPy 2.2.6, `bash replay.sh` contrôle
les empreintes, régénère les 1 200 lignes de mesures et vérifie les
transitions. Le CSV a été reproduit octet par octet localement.
Sur d’autres bibliothèques numériques, le témoin plafonné peut varier
si le seuil de troncature sépare des valeurs singulières égales.
