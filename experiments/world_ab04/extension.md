# AB-05 · exploration après l'échec en dimension 16

18 décembre 2026. AB-04 montre une forte perte de puissance avec 14 nuisances.
Sur de nouvelles graines, n=128, d=16, σ=0,35. Deux présentations appariées :
identité et rotation orthogonale commune à tout le lot (QR gaussien avec
correction de signe, tirage indépendant à chaque lot, commun aux encodeurs).
La rotation conserve toutes les distances. Aucune coordonnée désignée.
Comparer la statistique à noyau normalisé du pilote, la sonde ridge, le maximum
sur les axes du moment gaussien croisé à largeur 0,5, et le maximum des
corrélations croisées linéaires brutes. Tester également une banque de 32
directions sphériques pour le moment gaussien. Les axes et les directions
sont communs aux deux moitiés. Même budget de labels, coûts différents.
Taux et seuils calculés comme AB-04, séparément par repère. Calibration
8400000+ (399), test 8500000+ (512), graines 8300000+ du bloc précédent
toujours réservées jusqu'à 8399999. Exploratoire. Ne retenir aucune conclusion
de supériorité générale de la comparaison. L'hypothèse est que le maximum
sur les axes récupère le signal lorsqu'il est aligné et perd cet avantage
après rotation. Critère descriptif, détection E3m et fausses alertes E3.
