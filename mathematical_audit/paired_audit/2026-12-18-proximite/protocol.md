# Plan du 18 décembre, avant calcul

Banque binaire à trois indices de chaque classe, positions entières 0 à 3,
toutes les 4⁶ affectations, répétitions comprises. Distance absolue, lecteur
réel 1-Lipschitz. Marges requises −1 et +1 incluses. Une arête si d < 2.
Chercher d'abord les échecs du comptage brut, de d ≤ 2 et du transfert
sans marge. Puis exiger zéro désaccord entre minimum de violations par
énumération des scores entiers bornés à [−1,1] et couverture minimale par
énumération des sous-ensembles d'indices. Vérifier E ≤ C ≤ 3E et la
réalisation par cônes sur toutes les couvertures. Le calcul seul ne suffit
pas pour les lecteurs réels. Objectif Lean, prouver les deux directions
de la couverture et transférer un minorant au tirage par tickets.

## Extension après le premier calcul, avant le contrôle des témoins

Huit états uniformes de la campagne collisions. Distance euclidienne, m=1/4.
E3r normalisé, E4 et E4 augmenté du seul scalaire B₁/8. Vérifier par
couverture exhaustive les minima prédits 0, 4, 4 et par égalités exactes
les nombres de collisions 0, 4, 0. Une seule discordance invalide ce contrôle.
