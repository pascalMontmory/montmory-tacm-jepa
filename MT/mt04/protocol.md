# MT-04 · Plan avant mesure, 21 décembre 2026

Sept tâches binaires de MT-03, une par phase, en sept rotations de
l'ordre initial et sept rotations de son inverse. À l'inférence, le nom
de tâche est connu. Une seule paire de matrices de transition et une
seule lecture pour toutes les tâches, avec un vecteur de départ par
tâche. Aucun exemple ancien relu par l'apprenant en ligne.

Chaque phase reçoit les réponses aux concaténations p, éventuellement
un bit, puis s. Préfixes p de longueur 0 à 5. Suffixes s de longueur
0 à 5 complétés par les suites de 6 à 11 uns, pour représenter des
périodes différentes. Mots d'apprentissage de longueur maximale 17.
Relever le nombre de mots distincts. Aucune étiquette de test en entrée.

À partir de H[p,s] et des deux blocs décalés H_b, accumuler les trois
produits HᵀH, HᵀH₀, HᵀH₁. Mémoriser par tâche la ligne du préfixe vide.
Recalculer le sous-espace propre à chaque phase (seuil relatif 10⁻¹⁰
sur les valeurs propres). Comparaisons sur les mêmes observations et
les mêmes vecteurs de départ :

- référence par lots avec tous les blocs empilés et SVD directe,
- mise à jour des produits cumulés avec rang plafonné à six,
- remplacement des produits par ceux de la dernière tâche seule.

Après chaque phase, tester toutes les tâches vues sur les mêmes 1 024
mots de 24 bits et 1 024 mots de 64 bits, tirages uniformes, graine
4500. Seuil de décision 0,5. Mesurer l'exactitude initiale et finale,
le maximum de perte entre le meilleur score antérieur et un score
ultérieur et les désaccords avec le calcul par lots. Critère strict
de réussite, aucune erreur du modèle cumulatif à aucune phase des
14 ordres. Compter les octets persistants de l'apprentissage en float64,
hors modèle dérivé, données de la phase courante et espace de calcul.
Les ordres et les longueurs partagent les mêmes tâches, sans inférence
statistique entre ces mesures.
