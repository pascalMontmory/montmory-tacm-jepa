# AB-04 · protocole exploratoire du 18 décembre 2026

Question : le moment croisé reste-t-il discriminant sans table de fréquences
connue sur des représentations continues ? Aucune modification du pilote AB-01.
Même tâche Y=B₁(t+2), même loi de transition. Tirer directement (A,B,Y) au
temps de la sonde, un exemple indépendant par épisode. Codes utiles E2, E3,
E3u et E3r. Codes déficients E1 et E4. Nouveau témoin E3m=(2A+B')/√5,
B' indépendant de B. Même loi marginale que E3, Y indépendant.
Bruit additif normal indépendant d'écart-type 0,05 ou 0,35 dans les deux
coordonnées, avec 0 ou 14 coordonnées gaussiennes parasites de variance 1.
Échantillons de 32 ou 128 étiquettes. Aucune coordonnée signalée aux sondes.

Deux moitiés indépendantes. Même budget de labels pour tous. Scores élevés
si le code est utile. Comparer les moyennes des produits YᵢYⱼ sur les paires
entre moitiés pondérées par noyau gaussien (largeur médiane des distances,
largeur fixe 0,5), la moyenne symétrique des prédictions continues normalisées
par ligne multipliées par Y (largeur 0,5), et la précision symétrique de
sondes 1-NN, 5-NN, ridge linéaire avec constante (pénalité 1 sur les pentes).
Pas d'apprentissage de largeur. Ex æquo des scores départagés par tirage
uniforme auxiliaire indépendant des observations, commun aux méthodes.

Par scénario et méthode, calibrer sur 399 lots par code utile, graines
8100000 à 8100398, prendre le minimum des quatre 20es scores ordonnés.
Alerte si strictement inférieur. Sous échangeabilité le taux marginal de fausse
alerte par code utile est au plus 5 %, sans garantie conditionnelle au seuil
réalisé ni sur code inédit. 512 lots neufs par code et scénario, graines
8200000 à 8200511. Appariement par graine entre méthodes, scénarios, codes.
Conserver les scores et afficher Wilson 95 % conditionnel à la calibration.
Critère descriptif principal : fréquence d'alerte sur E3m et fausses alertes
sur E3. Aucun choix de méthode confirmatoire, aucune inférence industrielle.

Contrôle complémentaire indépendant de la calibration : pour 5-NN uniquement,
utiliser la première moitié comme apprentissage et la seconde comme test.
Calculer la borne basse binomiale exacte unilatérale à 95 % de la précision
et compter les lots dont la borne dépasse 70 %. Cette garantie ponctuelle
suppose les épisodes iid et une sonde préfixée. L'absence de certificat
n'implique pas que toute information a disparu. Réserver 8300000+.
