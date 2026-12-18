# AB-17 · 18 décembre 2026 · Pilote CPU exploratoire

Objectif indicatif fixé après AB-16 : moyennes sur H bruité ≥ 98 % sur
A₁ courant ET ≥ 90 % sur B₁ futur. Même protocole de sonde corrigé, modèle,
perte prédictive, SIGReg, lots, optimisation et budget de 300 pas qu'AB-16.
Douze graines inédites appariées 171000 à 171011, toutes publiées. Aucun
choix de point de contrôle. Modèle partagé aux deux instants. Ni étiquettes
ni futur à deux pas dans l'apprentissage. Le pas supplémentaire du monde
AB est tiré pour garder le même générateur de données, puis ignoré.

Comparer SIGReg, SADL, SIGReg + λ C₁ pour λ fixe dans {0,15, 0,25, 0,35,
0,50}, puis deux contrôleurs. C₁ est le cosinus des matrices de projections
centrées. Dans une représentation isotrope de deux bits A et deux bits B,
la corrélation à un pas en population est (0,98+0)/2 = 0,49.
Hypothèse : une corrélation trop forte signale la domination de A.
Ce repère utilise la structure connue du monde. Ce n'est pas une garantie
de lecture de B, notamment en présence de masquage.

À chaque pas, observer C₁ sans gradient pour choisir le poids de C₁.
Réactif : s=C₁. Avec mémoire : s₀=0,49 puis s ← 0,9s+0,1C₁.
λ = clip(0,25 + 1,5(s−0,49), 0, 0,5). Le gradient traverse C₁ dans la
perte mais pas λ. Le second contrôleur est une moyenne exponentielle
à état markovien, sans hypothèse d'ergodicité. Ces règles sont inspirées
de TACM. Elles ne constituent pas une invention mathématique.

Mesures principales : les deux moyennes de précision et les différences
appariées mémoire moins chaque autre méthode sur chaque tâche. IC de
Student descriptifs à 95 % et simultanés par Bonferroni sur 14 écarts.
Ne pas conclure à un apport de la mémoire si elle ne bat pas le réactif
sur au moins une tâche sans perte de plus d'un point sur l'autre
(bornes basses simultanées > 0 et > −0,01). Pas de confirmation.
Rapporter aussi MSE, dispersion, rang, contrôle B₁ à un pas, temps, poids,
et fidélité de la décision future au bit B₁ courant. La précision attendue
sur le futur vaut 0,1 + 0,8 × cette fidélité pour du bruit futur indépendant.
Conserver l'objectif brut même si la réalisation empirique du plafond de
90 % fluctue. Aucun déplacement de seuil après observation.
