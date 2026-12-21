# MT-12 · Plan avant calcul, 21 décembre 2026

Sur les huit textes de MT-11, construire sans gradient une mémoire de
suffixes d'octets. Aucun découpage linguistique. Les 80 premiers pour
cent servent à la construction. Aucun réglage sur les 10 % suivants,
qui servent de contexte avant le test sur les 10 % finaux. Les textes
sont déjà connus des études précédentes. Comparer MT-11 à titre de repère
car cette étude utilisait aussi les 10 % de calibration.

1. Création. Allonger chaque suffixe observé en ajoutant un octet à
   gauche, de 1 à 16 octets. Exiger au moins quatre observations avec
   successeur. La distribution de départ est l'unigramme avec une unité
   de masse uniforme. À chaque longueur, interpoler les fréquences du
   contexte de support N avec la distribution précédente, dans les
   proportions N et D, D étant le nombre de successeurs distincts.
2. Suppression. Garder un contexte si le gain cumulé d'apprentissage
   dépasse strictement un bit par rapport aux suffixes plus courts
   déjà retenus. Pour noter chaque occurrence retirer son seul successeur
   des comptes à tous les niveaux et de l'unigramme, recalculer D et
   garder la liste candidate fixe. Ce diagnostic interne emploie des
   fenêtres qui se chevauchent. Autoriser les descendants même si un
   suffixe plus court ne passe pas le seuil.
3. Fusion. Réunir les histogrammes proportionnels après division par le
   PGCD des comptes non nuls. Conserver N par clé pour l'interpolation.
   Tester l'égalité des probabilités des cibles avant et après fusion à
   10⁻¹² près. Mesurer la mémoire numérique du modèle en tableaux non
   compressés, avec clés, supports et index. Exclure les structures
   temporaires et l'interpréteur Python.
4. Projection. Sur les distributions fusionnées, appliquer séparément
   une projection spectrale au rang 64, pondérée par les supports cumulés
   de chaque prototype, selon le principe de MT-10. Garder N et D de
   chaque clé. Retour au niveau précédent si la projection est vide.

Mesurer les pertes à 1, 2, 4, 8 et 16 octets de profondeur maximale
avec la même base de prototypes. Critère principal : la mémoire élaguée
et fusionnée à 16 doit réduire le stockage sur les huit livres par rapport
à la mémoire complète et rester au plus 0,01 bit par octet au-dessus
de celle-ci sur chaque livre. Tester séparément l'avantage du spectral
sur la fusion exacte et l'effet de l'élagage. Rapporter les deux séries
de quatre textes et les résultats pondérés par les octets. Aucun seuil
modifié après lecture des résultats.
