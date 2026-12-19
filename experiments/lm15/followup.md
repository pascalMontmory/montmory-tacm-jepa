# Analyse complémentaire après LM-15 · Granularité du gel

Après l'échec du gel des matrices, estimer l'effet de masquer uniquement
le gradient des poids associés à un canal SwiGLU (une ligne gate et up,
une colonne down, soit 1 728 coordonnées). Le passage avant reste dense.
Classer les 46 080 canaux par énergie moyenne du gradient sur les quatre
fenêtres de calibration LM-15. Masquer les 4 608 premiers pour comparer
à neuf matrices et calculer aussi le plus long préfixe du classement qui
respecte 1 % d'erreur sur chaque fenêtre de calibration. Appliquer les deux
choix sans adaptation aux quatre fenêtres commençant à 3584, jamais utilisées
pour LM-15. Calculer le plafond avec le classement exact propre à chaque
fenêtre. Étude de normes sur gradients denses, sans accélération implicite.
