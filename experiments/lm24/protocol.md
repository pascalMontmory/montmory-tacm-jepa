# LM-24 · Ajustement complet de SmolLM2-135M avant mesure

Tester le contrôle matriciel à coefficient 0,66, arrondi de la moyenne
des deux coefficients pilotes de LM-21, sur de vraies mises à jour.
Deux passages des quatre livres LM-08, aux offsets 24 576 et 30 720
dans les segments tokenisés. Pour chacun, 8 fenêtres de 64 cibles par
livre pour apprendre, 2 fenêtres par livre pour évaluer à offset +1 024.
Estimer m avec une fenêtre par livre à offset −512, puis le mettre à jour
comme LM-21 (poids du dernier lot 0,1). Fréquence exacte des cibles sur
les 32 fenêtres d'apprentissage seulement. Tirage uniforme avec remise.

Repartir du même checkpoint à chaque bras. Deux graines par passage
(1101, 1102 et 1201, 1202), ordre dense/corrigé alterné. SGD sans élan
ni pénalité, taux 0,0001 de LM-09, CPU float32, tous les paramètres,
un exemple par mise à jour, pas de cache ni de dropout. Évaluer la perte
réservée initiale puis après 6 et 12 pas. Vérifier la première mise à
jour sur la matrice liée et les gradients des 272 tenseurs. Temps hors
chargement et validation, préparation du contrôle incluse.

Critère exploratoire de poursuite à douze pas, gain moyen ≥ 0,001 nat
par token face au dense dans chaque passage, au moins 3 gains sur 4,
surcoût médian ≤ 10 %. Distinguer l'effet du réglage SGD lui-même de celui
de la correction. Aucune sauvegarde de poids ni modification du checkpoint.
