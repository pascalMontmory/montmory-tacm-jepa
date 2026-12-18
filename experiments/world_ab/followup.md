# AB-02 · extension exploratoire après AB-01, 18 décembre 2026

Le terme SIGReg inverse le classement E1/E3 et la sonde linéaire ajustée
échoue sur E3. Conserver ces résultats. Explorer le bruit gaussien ajouté
après encodage sur Eδ=(A+δB)/√(1+δ²), décodeur du plus proche voisin sur
les quatre niveaux de la première coordonnée. Explorer E4 avec A₂ constant
par épisode, indépendant, uniforme, pour rendre le masquage indétectable à
toute longueur d'historique passif. Ne pas modifier le pilote initial.

AB-03 · fixé avant nouveau tirage. Ajouter une statistique conditionnelle à
deux échantillons, inspirée des moments croisés. Par code z de fréquence p(z)
connue ici, estimer la moyenne des produits Y_i Y_j 1[Z_i=Z_j]/p(Z_i)
entre deux demi-lots indépendants. Espérance = E[E(Y|Z)²], soit 0 ou 0,64.
Le pilote utilise la loi uniforme des codes, cardinal 4 ou 16. Alerte sous
0,32 (milieu des deux valeurs théoriques, pas une calibration à 5 %).
Comparer la précision d'une table majoritaire apprise sur la première moitié,
évaluée sur la seconde, seuil 70 %, égalités tranchées à +1. Lots de
32, 128 et 512 exemples, 512 graines 7600000+. E4 au temps t a la même
loi jointe avec Y pour les deux variantes de masquage. Cette extension est
supervisée par Y, sans accès aux bits cachés pour les diagnostics. Aucun
avantage présumé sur la sonde classique. Ce choix du seuil connaît le monde.
