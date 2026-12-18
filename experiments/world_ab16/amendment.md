# 18 décembre 2026 · Correction de la sonde après lancement

Dans le pilote initial, le centrage des représentations pour calibrer
le bruit de la sonde dépendait de la moyenne des 6144 entrées. Aucun label
de test utilisé. Pour isoler le test, le second lancement centre sur les
2048 entrées d'ajustement uniquement et conserve les poids. Aucun autre
paramètre, critère ou budget modifié. Les résultats du premier passage
restent dans pilot/. Les deux traces d'optimisation sont comparées octet
par octet. La durée exclut la sérialisation des poids, mais inclut la
construction du module SADL et le calcul de sa référence à chaque pas.
