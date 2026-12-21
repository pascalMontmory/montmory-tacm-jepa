# MT-01 · Apprendre une relation avec des exemples manquants

**21 décembre 2026.** La mise à jour incrémentale reproduit les prédictions
par lots mais échoue au critère de robustesse dès que des données manquent.
Avec une hypothèse supplémentaire de cinq états déterministes observables,
la variante discrète retrouve la règle exacte sur 97 des 100 tirages de
confirmation avec 64 exemples sur 255.

## Étude principale

[Protocole](protocol.md) · [Calcul](run.py) · [Mesures](results.csv)

Un mot de bits représente un entier. Son étiquette est le reste de sa
division par cinq. On révèle progressivement des étiquettes de mots de
longueur zéro à sept. Chaque ligne agrège 20 permutations. Les tests à
huit bits sont exhaustifs. Les trois autres longueurs utilisent chacune
1 024 tirages fixes. Le succès exige au moins 99 % à chacune des quatre
longueurs. Le seuil collectif était de 18 succès sur 20.

| Exemples | Flux à 64 bits | Succès du flux | Complétion sur mots courts cachés | Complétion à 64 bits | Succès après complétion |
|---:|---:|---:|---:|---:|---:|
| 26 | 19,85 % | 0 | 38,43 % | 20,12 % | 0 |
| 64 | 20,01 % | 0 | 92,57 % | 21,31 % | 0 |
| 128 | 20,01 % | 0 | 99,84 % | 32,75 % | 0 |
| 191 | 53,79 % | 2 | 100 % | 76,43 % | 6 |
| 255 | 100 % | 20 | — | 100 % | 20 |

La méthode adapte l'[apprentissage spectral de réseaux récurrents](https://proceedings.mlr.press/v89/rabusseau19a.html).
Pour les préfixes et suffixes de zéro à trois bits, trois blocs représentent
les classes des concaténations ps, p0s et p1s. Une classe absente reçoit
cinq probabilités égales. Chaque observation modifie ses occurrences et
la matrice de Gram du premier bloc. On conserve les blocs et on recalcule
les vecteurs propres aux points de mesure. Le calcul par lots utilise
une SVD directe. Les prédictions coïncident sur les 100 points de mesure,
avec une tolérance de 10⁻¹⁰ pour les ex æquo.

La complétion alterne 40 fois approximation de rang cinq, réconciliation
des occurrences du même mot, projection sur les distributions de classes
et restauration des observations. Cette étape repart des données à chaque
mesure. Seule la mise à jour des blocs et de la matrice de Gram est
incrémentale. Aucun test d'oubli ou de mémoire bornée n'a été réalisé.

## Projection déterministe, exploration puis confirmation

[Code](discrete.py) · [Exploration](discrete.csv) · [Plan de confirmation](holdout.md) · [Confirmation](holdout.csv)

Après lecture des résultats, on impose qu'une classe détermine entièrement
l'état. Avec W la lecture du modèle complété et A la transition, on calcule
W⁻¹ A[b] W et garde la destination de score maximal dans chaque ligne.
La classe initiale est choisie de même. Le modèle ne reçoit pas la formule
de transition. Le contrôle vérifie ensuite l'état initial zéro et les dix
transitions r → (2r + b) modulo cinq. Leur égalité suffit par induction
pour tout mot binaire, quelle que soit sa longueur.

Sur les 20 permutations exploratoires, aucun automate exact à 26 exemples,
puis 20 sur 20 à chaque autre niveau. Après gel de la méthode, sur 100
nouveaux masques de 64 exemples, 97 automates exacts, au-dessus du seuil
de 90. Les graines 3034, 3035 et 3045 ratent chacune une transition.
L'exactitude moyenne des réponses à 64 bits est de 97,59 %. Cette
confirmation change les masques et conserve la même relation. Elle ne
démontre ni que la factorisation est indispensable ni que les états
d'un texte naturel sont directement observables.

## Vérification

Depuis ce dossier, avec NumPy 2.2.6, exécuter `python check.py results.csv`
pour recalculer les tableaux. La commande `bash replay.sh` vérifie les
empreintes, refait les expériences dans un dossier temporaire et compare
les trois CSV octet par octet. Ce rejeu a réussi sur la machine de mesure.
