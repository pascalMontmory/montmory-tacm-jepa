# AB-19 · TACM-Anchor · 18 décembre 2026

Pilote exploratoire semi-supervisé. Peut-on améliorer la lecture de B₁
futur depuis H pendant l'apprentissage en utilisant 16 ou 64 cibles
différées distinctes ? Une intervention conditionnelle fait-elle mieux
qu'une tête auxiliaire toujours active à budget d'étiquettes identique ?

Même monde, réseau, SIGReg, pas d'Adam, lots, 300 pas et sondes qu'AB-17.
Douze graines fraîches appariées 191000 à 191011. Comparer SIGReg et SADL
sans étiquettes puis, sur SIGReg, deux variantes à chaque budget. Ajouter
un contrôle négatif avec 64 cibles permutées pour la variante conditionnelle.
Les 16 premières paires de la banque de 64 forment le petit budget.
Les épisodes d'ancrage proviennent d'un flux indépendant de l'apprentissage
et des sondes. Même espace fini de 16 entrées, donc chevauchement possible
des états. Une banque réutilisée 300 fois ne fournit pas 300 fois plus
d'informations indépendantes. Les 2048 étiquettes d'ajustement de la sonde
et les 4096 de test sont réservées à l'évaluation finale.

Une même tête linéaire lit H0. L est l'entropie croisée binaire moyenne
sur la banque, Y=B₁ à t+2. Variante simple +0,25 L. TACM-Anchor v0
+0,25 max(0,L−h) avec h=−0,9 ln(0,9)−0,1 ln(0,1), entropie du bruit
connu. La pénalité cesse d'agir si la banque atteint ce repère de population.
Ce seuil n'est ni une garantie de généralisation ni un test séquentiel.
Calculer L à chaque pas, sans économie de calcul présumée. Même tête
initiale pour les variantes et mêmes poids initiaux pour le tronc.
Pas de gradient de tâche vers la projection via la branche auxiliaire.
La tête est retirée avant les sondes habituelles. Mesurer aussi sa précision
directe sans étiquette d'ajustement supplémentaire, sur les tests propres.

Rapporter toutes les graines, le taux d'activation, MSE et les deux
lectures H bruitées. Contrastes principaux sur B futur et A courant :
Anchor moins simple et Anchor moins SIGReg aux deux budgets.
Intervalles de Student appariés avec Bonferroni sur ces huit écarts.
Signal exploratoire à un budget si borne basse B > 0 et borne basse A
> −0,01 face au comparateur concerné. Rapporter séparément les seuils
initiaux sur les moyennes A ≥ 98 % et B ≥ 90 %. Contrôle permuté et
minimum des quatre lectures de population en analyses secondaires.
Aucune sélection de point de contrôle. Aucun transfert de la preuve AB-15.
