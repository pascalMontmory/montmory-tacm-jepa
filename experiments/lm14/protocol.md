# LM-14 · Protocole avant mesure

SmolLM2-135M gelé pour la cartographie, puis différentiation de tous
les paramètres à poids fixes. Utiliser les quatre segments LM-08.
Cartographier la règle LM-13 à masse exacte par paires dans chaque
tête de chacun des 30 blocs, entrées denses, tokens 0 à 511. Partager
la moyenne des valeurs du préfixe 1 à 352, requêtes 384 à 511. Dans
chaque couche, sélectionner le plus grand ensemble de têtes respectant
sur chaque extrait 5 % d'erreur L2 par tête et 1 % sur la couche avant
projection. Départager par la plus petite erreur maximale de couche
puis par ordre lexicographique. Figer cette carte avant le test.

Évaluer sur les tokens 1024 à 1535, cibles décalées de 1 aux 128 dernières
positions. Comparer au calcul dense de même implémentation la règle LM-13
(bloc 30, têtes 3 et 4 par groupes de 2 et 4), puis le cumul de la carte
par paires. Contrôle numérique par groupes de taille 1 sur les têtes LM-13.
CPU float32, sans cache ni dropout. Rapporter perte et erreur relative L2
du gradient global sur les 134 515 008 paramètres. Contrôle exigé à 1e-5
de perte et 1e-4 de gradient. Pour poursuivre une variante, exiger sur
chaque extrait un écart absolu de perte ≤ 0,001 et une erreur de gradient
≤ 1 %. Compter les produits QK et AV évités sur les 30 blocs et 512
positions visibles. Aucun gain de vitesse déduit de ces comptes.
