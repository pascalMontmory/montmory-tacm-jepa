# Contrôle exploratoire après lecture du test

Les deux familles ont choisi le rang 64 et le contexte 2 sur chaque
livre. Comparer à réglages inchangés la prédiction spectrale brute
normalisée et le trigramme empirique avec la même masse de rappel.
Pour le contexte ab, donner le poids N(ab)/(N(ab)+10) au modèle
conditionnel et le reste au bigramme lissé. N compte les occurrences
avec successeur dans l'apprentissage. Cette variante utilise donc des
fréquences supplémentaires. Vérifier également l'égalité des calculs
vectorisés avec une lecture de gauche à droite sur des positions fixes.
Aucune modification de la décision principale.
