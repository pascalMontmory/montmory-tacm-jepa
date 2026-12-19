# LM-16 à LM-20 · Protocole avant entraînement

Reprendre Decoder de LM-01, tête prochain octet, 256 symboles, contextes
de 64 octets. Chacun des quatre livres vérifiés de LM-08 fournit 512
fenêtres d'entraînement contiguës au milieu du fichier et 64 fenêtres
réservées après une séparation de 4 096 octets. Même poids initial dans
chaque paire, graines 101 à 108, ordre des variantes mélangé. AdamW 0,003,
256 mises à jour de huit fenêtres, un thread CPU par entraînement. Mesurer
la perte réservée en nats par octet tous les 64 pas. Chronométrer
préparation spécifique et entraînement hors évaluations, machine partagée.

- Référence, huit fenêtres uniformes indépendantes avec remise.
- LM-16, mêmes tirages, corriger le gradient du biais de sortie en remplaçant
  la fréquence cible du lot par la fréquence exacte de l'ensemble train.
- LM-17, stratifier par livre. Estimer la dispersion des gradients complets
  à l'initialisation sur huit exemples par livre. Une place par livre puis
  quatre attribuées par réduction marginale de variance estimée. Pondérer
  chaque livre à 1/4. Témoin supplémentaire uniforme deux par livre.
- LM-18, permutation aléatoire du corpus, sans remise sur l'époque.
- LM-19, probabilité moitié uniforme, moitié proportionnelle à l'entropie
  empirique des octets cibles de la fenêtre. Corriger la perte par 1/(Np).
- LM-20, mêmes tirages que la référence, table de gradients du biais de
  sortie par fenêtre. Soustraire la moitié de la différence entre moyenne
  mémorisée du lot et moyenne de table avant mise à jour. Table nulle
  au départ. En cas de doublon, conserver une seule observation.

Retenir pour réplication sur de nouveaux passages si baisse moyenne à 256
pas ≥ 0,01 nat par octet face à la référence, au moins 7 victoires sur 8
et surcoût médian des ratios appariés ≤ 10 %. Pour LM-17, comparer aussi
au témoin stratifié. Étude exploratoire, cinq pistes, aucune garantie de
convergence. Pour LM-16 et LM-20 mesurer aussi la dispersion du gradient
de biais corrigé à poids identiques sur des lots de diagnostic hors chrono.
