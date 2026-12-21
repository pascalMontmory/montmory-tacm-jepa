# MT-03 · Plan du 21 décembre 2026 avant mesure

Le modèle ne reçoit que des mots et un bit final. Cinq tâches comptent
les uns et répondent vrai si le compte est multiple de k pour k de 2 à 6.
Deux autres testent la divisibilité de l'entier binaire par 3 et 5.
Le mot vide vaut zéro. Dans chaque tâche, les k états sont accessibles
et discernables. Le rang attendu k sert uniquement à l'évaluation.

Au stade d de 1 à 5, ajouter tous les mots jusqu'à la longueur 2d+1.
Former une matrice de Hankel avec tous les préfixes et suffixes de
longueur au plus d. Refaire la SVD à chaque stade. Retenir les valeurs
singulières strictement supérieures à 10⁻¹⁰ fois la première. Comparer
avec le même modèle plafonné au rang deux. Aucun rang cible fourni au
calcul. Décision positive si le score atteint 0,5.

Tester sur les 4 096 mots de longueur 12 et 1 024 mots de longueur 64
(graine 4300), mêmes tests pour tous les stades. Critère principal au
dernier stade, rang exact et zéro erreur sur les deux tests pour les sept
tâches. Mesurer aussi les paliers, sans arrêt anticipé.

Contrôle de sensibilité au dernier stade, inverser exactement 20 des
2 047 étiquettes d'apprentissage, graines 4400 à 4419. Conserver le
même seuil. Rapporter le rang médian et les succès conjoints. Cette
expérience distingue l'ajustement à des exemples propres de la robustesse
au bruit. Elle ne modifie pas la règle sous-jacente en cours de flux.
