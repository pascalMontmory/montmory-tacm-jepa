# LM-26 · Plan du 21 décembre 2026 avant calcul

Apprendre le reste modulo cinq de l'entier écrit en binaire, zéros initiaux
admis, mot vide de valeur zéro. Toutes les 255 chaînes de longueur 0 à 7
avec leur seule classe finale. Test exhaustif de longueur 8, puis 1 024
tirages uniformes par longueur 16, 32 et 64, graine 2600. Aucun état
intermédiaire fourni pendant une séquence.

Comparer à données égales un réseau récurrent bilinéaire appris par
factorisation spectrale, le même réseau par Adam et un GRU par Adam.
Rang principal 5 fixé d'après le nombre de classes, contrôles 2, 4 et 8
(plafonnés au rang numérique). Préfixes et suffixes de longueur 0 à 3.
Adam plein lot, entropie croisée, 1 000 pas à 0,01, norme du gradient
limitée à 1, cinq graines 0 à 4, aucun choix de point de contrôle.
GRU à cinq unités. Mesurer temps CPU écoulé sur un fil et paramètres.
Critère de faisabilité sans gradient, 99 % ou plus à chaque longueur de
test. Comparaison descriptive, sans hypothèse de temps ou capacité égaux.
