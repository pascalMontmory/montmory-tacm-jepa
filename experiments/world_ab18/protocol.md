# AB-18 · 18 décembre 2026 · Pilote spectral

Même petit JEPA, données, optimiseur, 300 pas, 128 épisodes, 16 projections
et sondes qu'AB-17. Douze graines fraîches appariées 181000 à 181011.
Tester si répartir les contraintes de persistance sur quatre directions
favorise la lecture simultanée des deux facteurs. Aucune étiquette
d'entraînement. Structure du monde connue, aucune revendication de nouveauté.

Baselines : SIGReg, SADL et contrôle à mémoire AB-17. Pour isoler la
géométrie, ajouter à MSE + 0,03 SIGReg les cinq variantes suivantes.

- iso : ||V−I||²_F/4, V covariance centrée de Z0 avec diviseur N.
- mean1 : iso + 2 (moyenne des quatre valeurs propres de R1 − 0,49)².
- spec1 : iso + 2 moyenne des écarts quadratiques du spectre ordonné de R1 à (0,0,0,98,0,98), soit deux zéros et deux 0,98.
- mean12 : mean1 + 2 (moyenne du spectre de R2 − 0,8802)².
- spec12 : spec1 + 2 moyenne des écarts quadratiques du spectre ordonné de R2 à deux 0,8 et deux 0,9604.

Rj est la covariance croisée symétrisée entre Z0 et Zj, blanchie par
Cholesky de la moyenne des deux covariances plus 0,01 I. Les cibles
sont les persistances idéales sans ridge du code linéaire isotrope.
Les deux dernières variantes voient le troisième instant et coûtent plus.
Aucune contrainte sur l'alignement des vecteurs propres entre les délais.

Critère principal par graine : minimum des quatre précisions des sondes
linéaires de population sur H bruité (diagnose.py AB-17), bits courants.
Comparer spec1−mean1 et spec12−mean12 par différences appariées de moyennes,
IC de Student simultanés 95 % Bonferroni sur les deux écarts. Conclure à
un signal exploratoire seulement si la borne basse est positive. Fournir
aussi les différences par graine. Maintenir séparément les seuils AB-17
A₁ ≥ 98 % et B₁ futur ≥ 90 % sur les moyennes des sondes empiriques,
les contrôles négatifs, MSE, gradients et durées. Pas de sélection de
checkpoint ni ajustement des coefficients. Étude exploratoire.
