# LM-07 · vérification complémentaire après lecture du résultat principal

Le mélange global de probabilités diminue la perplexité face au modèle brut
sur les quatre extraits initiaux. Vérifier ce constat sur les cinq derniers
blocs disjoints de 257 tokens de chaque segment de test, sans recouvrement
avec les dix blocs initiaux. Conserver les poids du mélange et de la
correction globale de scores choisis précédemment, sans recalibration.
Critère descriptif, le mélange doit battre le modèle brut sur les quatre
extraits. Rapporter aussi la table seule et le mélange au même poids
avec la table de l'autre texte de même langue. Ce contrôle change aussi
la taille de la table. Examiner les cibles après les 64 premières de chaque
bloc pour voir si le bénéfice dépend du contexte très court. Cette analyse
complémentaire a été choisie après les mesures principales. Les ouvrages
et les paramètres de calibration sont les mêmes.
