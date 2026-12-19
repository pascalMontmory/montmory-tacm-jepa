# LM-15 · Protocole avant mesure

Sortir de l'attention. Comparer à poids fixes sur SmolLM2-135M deux
façons d'économiser des produits matriciels dans les 30 MLP SwiGLU.
Même jeu LM-08, 512 entrées et 128 dernières cibles décalées, CPU float32.
Calibrer sur les positions 1536 à 2047 de chacun des quatre segments.
Figer les choix avant le test sur les positions 2560 à 3071, cibles
jusqu'à 3072. Aucun réglage sur le test.

A. Retirer physiquement 96 canaux sur 1536 par MLP (6,25 %), mêmes indices
pour gate, up et down. Classer par E[z²] fois la norme carrée de la colonne
de sortie, z étant l'activation après produit SwiGLU. Comparer au classement
par la seule norme carrée. Moyenne sur les 2048 tokens de calibration.
Les gradients manquants sont comptés comme nuls dans l'espace initial.

B. Éviter uniquement les gradients de poids de 9 des 90 matrices MLP
(tailles identiques), en conservant la dérivée par rapport aux entrées.
Choisir les neuf plus faibles énergies de gradient moyennes de calibration.
Comparer au gel des trois MLP entiers les moins énergétiques. Calculer
aussi a posteriori le meilleur budget possible à neuf matrices sur chaque
test, via les gradients denses. Auditer les énergies de toutes les matrices
d'attention, MLP, embeddings et normes.

Mesurer écarts de perte et de gradient L2 global sur les 134 515 008
paramètres, contrôle dense et gel réel. Retenir pour un chronométrage si
chaque passage vérifie |Δ perte| ≤ 0,001, gradient relatif ≤ 1 % et au
moins 3 % des multiplications des projections MLP avant et arrière évitées.
Pour le gel, vérifier aussi la décomposition orthogonale sur les tenseurs.
Aucun pas d'optimiseur, aucune conclusion de convergence.
