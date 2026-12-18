# AB-15 · 18 décembre 2026 · Arrêt anticipé exact

Reprendre sans réestimation les deux tests d'AB-14. Les accords iid ont
probabilité 9/10 (ou 1/10 si orientation inversée) sous U et 1/2 sous V.
Défaut si le nombre final d'accords appartient à [0,9] sur 13 ou [5,12]
sur 17. Référence principale : arrêter à la première étape où toutes les
complétions donnent le même verdict. Exiger zéro changement sur chaque
chemin. Mesurer moyenne, quantile 95 %, maximum et loi d'arrêt par monde.

Extension exploratoire séparée : ajouter une seule lecture à k=1,...,n−1.
À cette lecture déclarer V si le score est ≤ a, U si ≥ b, continuer sinon.
Score = accords pour le test orienté, maximum des accords et désaccords
sinon. Examiner tous les entiers −1 ≤ a < b ≤ k+1. En dehors de k,
conserver l'arrêt certain, prioritaire même à k. Exiger ≤ 5 % par sens et
orientation sur la règle complète. Minimiser la pire moyenne de coût puis
la somme des moyennes puis (k,a,b) lexicographique. Comparer les règles
retenues par énumération de chaque suite binaire et récurrence indépendante.
Aucun entraînement ni coût mural estimé. Recherche exacte dans ces lois,
sans validation hors modèle.
