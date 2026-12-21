# MT-03 · Découvrir le rang avec une seule sortie binaire

**21 décembre 2026.** Sur les sept tâches sans bruit, le calcul retrouve
le rang attendu au dernier stade et réussit les 5 120 tests par tâche.
Avec environ 1 % d’étiquettes inversées, il retient trop de dimensions.
La règle de seuil testée ne suffit donc pas pour des observations bruitées.

[Protocole](protocol.md) · [Correction du nombre de mots](correction.md) ·
[Calcul](measure.py) · [Étude principale](results.csv) · [Contrôle à 1 %](extra.csv)

## Des observations au rang

Chaque mot est associé à un seul bit. Pour les cinq premières tâches,
la réponse est positive si le nombre de uns est multiple de k. Pour les
deux autres, on teste la divisibilité de l’entier représenté en binaire.
Le modèle reçoit les étiquettes, sans connaître le diviseur ni les états.

Le calcul reprend la [méthode spectrale de MT-01](../mt01/) avec une
sortie scalaire. À chaque stade, la matrice H contient les réponses aux
concaténations de deux mots courts. Le rang estimé compte les valeurs
singulières qui dépassent 10⁻¹⁰ fois la plus grande. Deux blocs décalés
par les bits 0 et 1 fournissent les matrices de transition. Le calcul
refait la factorisation sur toutes les données disponibles à chaque stade.
Il ne s’agit pas d’une mise à jour continue à mémoire bornée.

## Rangs mesurés selon le nombre d’exemples sans bruit

| Relation | 15 | 63 | 255 | 1 023 | 4 095 | Rang attendu |
|---|---:|---:|---:|---:|---:|---:|
| Nombre de uns, k = 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| Nombre de uns, k = 3 | 1 | 3 | 3 | 3 | 3 | 3 |
| Nombre de uns, k = 4 | 1 | 2 | 4 | 4 | 4 | 4 |
| Nombre de uns, k = 5 | 1 | 1 | 3 | 5 | 5 | 5 |
| Nombre de uns, k = 6 | 1 | 1 | 2 | 4 | 6 | 6 |
| Entier binaire, k = 3 | 2 | 3 | 3 | 3 | 3 | 3 |
| Entier binaire, k = 5 | 1 | 4 | 5 | 5 | 5 | 5 |

Le vérificateur indépendant regroupe les lignes identiques de H et
vérifie que les lignes distinctes non nulles ont des supports disjoints.
Leur nombre donne alors le rang exact. Au dernier stade, les k états sont
observables dans les lignes et les colonnes. Le témoin plafonné au rang
deux réussit tous les tests uniquement pour k = 2. Les tests couvrent
tous les mots de longueur 12 et 1 024 mots tirés à longueur 64.

## Sensibilité aux étiquettes fausses

Sur 20 tirages par tâche, le rang médian varie de 15,5 à 19,5 pour
20 inversions (0,49 %) et de 27 à 30 pour 41 inversions (1,00 %).
À 1 %, aucun des 140 essais ne retrouve à la fois le bon rang et toutes
les réponses. Pourtant 82 essais sur 140 prédisent encore toutes les
réponses correctement. La précision seule masque donc la croissance
inutile de la représentation. Les sept relations sont synthétiques,
avec un domaine d’apprentissage exhaustif et une règle constante.

## Reproduction

Depuis ce dossier, `python3 check.py results.csv extra.csv` vérifie les
rangs sans NumPy et résume les observations. Avec NumPy 2.2.6,
`bash replay.sh` refait les calculs et compare les deux CSV octet par
octet. Ce rejeu a réussi localement. Les composantes à valeurs singulières
égales peuvent changer de base selon la bibliothèque numérique, notamment
lorsqu’une troncature coupe un groupe de valeurs égales.
