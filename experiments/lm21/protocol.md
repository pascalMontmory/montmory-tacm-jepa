# LM-21 · Protocole avant mesure

Étendre LM-16 à une projection sans biais. Si f est la fréquence des
cibles du lot et F celle de la population d'entraînement, ajouter au
gradient de la matrice de sortie (f−F) mᵀ. Choisir m avant le tirage,
moyenne mobile des états finaux des lots précédents, initialisée à zéro,
puis premier lot et lissage 0,9. Coefficient de correction fixé à un.
Conserver tous les autres gradients. En cas de poids partagé avec les
embeddings, appliquer une seule correction au gradient total partagé.

Deux architectures LM-01 sans biais de sortie, poids indépendant ou
partagé (embeddings initialisés avec écart type 0,02 dans le cas partagé).
Même corpus et passages LM-16, graines 301 à 308 puis 401 à 408, décalages
0 et −65 536 octets. Tirages uniformes identiques et poids initiaux
identiques par paire. AdamW 0,003, lots de 8, 256 pas. Perte réservée tous
les 64 pas. Temps hors validation et diagnostic, préparation incluse.
Au dernier pas, mesurer sur les 2 048 fenêtres d'entraînement la trace de
covariance de la contribution de projection du gradient à poids identiques.
Vérifier le centrage et isoler le poids partagé dans l'interprétation.
Retenir une architecture si, dans chaque série, gain moyen ≥ 0,01 nat par
octet, ≥ 7 victoires sur 8, ratio médian des temps ≤ 1,10 et variance
moyenne de projection réduite.

Diagnostic distinct sur SmolLM2-135M. Utiliser les quatre segments LM-08.
Deux populations de 16 fenêtres de 64 cibles (4 par livre) commençant
aux tokens 8192 et 16384 de ces segments. Estimer m avec une autre fenêtre
par livre, 512 tokens avant chaque population. F propre à la population.
À checkpoint fixe calculer par différentiation le gradient complet de
la matrice liée, sans mise à jour. Mesurer l'effet sur la trace de covariance
et vérifier numériquement le centrage. Aucun réglage sur la seconde série.
