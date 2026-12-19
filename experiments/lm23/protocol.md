# LM-23 · Budget CPU avant mesure

Transformer lié, lots, corpus et méthodes de LM-22. Trois bras, dense,
fixe et adaptatif. Deux nouvelles séries aux décalages +196 608 et
−196 608 octets, huit graines chacune (801–808 et 901–908). Mêmes poids
initiaux et même suite de tirages par paire, ordre mélangé. Quatre processus
à un thread. Utiliser le temps CPU du processus pour limiter l'effet des
attentes sur machine partagée. Inclure préparation des fréquences, tirage,
calcul des gradients, correction et AdamW, hors construction commune,
chauffe et validation. Arrêter au premier pas terminé atteignant quatre
secondes CPU. Évaluer aussi à deux secondes, sans remettre le compteur
à zéro. Journaliser les dépassements, le temps mural et le nombre de pas.
Vérifier que le budget était encore disponible avant le dernier pas.

Critère principal à quatre secondes, dans chacune des séries, gain moyen
de perte réservée ≥ 0,01 nat par octet face au dense, au moins 7 victoires
sur 8 et dépassement maximal de 1 % du budget. Pour recommander l'adaptatif
plutôt que le fixe exiger aussi une meilleure moyenne que le fixe dans
les deux séries. Même corpus de quatre livres, aucune conclusion GPU.
