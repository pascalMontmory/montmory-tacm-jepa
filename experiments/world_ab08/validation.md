# AB-09 · validation ciblée fixée le 18 décembre 2026 après AB-08

Conserver le seul candidat max(U1,U2/8,H3/48) et n=256. Comparateur principal
max(U1,U2/8,U3/48). Secondaires max(U1,U2/8), noyaux polynomial et gaussien
d'AB-08. Même loi et bruit. Calibration sur P1,P2,P3, 1999 graines 9000000+,
70e valeur minimale par code pour chaque méthode (niveau 3,5 %). Test sur
2048 graines 9010000+, P0 à P4. P4 est un contrôle négatif pour la portée
de la conclusion et doit rester publié même en cas d'échec. Ne pas s'en servir
pour recalibrer. Aucune mesure de vitesse. Comparaisons à budget égal de labels.

Conditions conjointes : bornes hautes des fausses alertes du candidat sous
6 % sur P1,P2,P3, borne basse de détection P0 supérieure à 75 %, borne basse
du gain apparié sur P0 au-dessus de 10 points contre la variante cubique brute.
Clopper-Pearson unilatéral au risque 0,05/6 pour chacune des six proportions
(trois alertes, une détection, deux discordances). Intervalles conditionnels
aux calibrations réalisées. Aucun autre contraste confirmatoire.
Contrôler le calcul par une formulation tensorielle explicite et un recomptage
indépendant des seuils. Ce test ne vise que des parités d'ordres un à trois,
sans extrapolation à des représentations apprises.
