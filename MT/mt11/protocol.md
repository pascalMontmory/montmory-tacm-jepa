# MT-11 · Plan du 21 décembre 2026 avant calcul

Tester une mémoire à contexte variable sans gradient. Reprendre les
huit textes de MT-10. Chaque livre fournit ses propres comptes sur les
80 premiers pour cent, ses poids de mélange sur les 10 % suivants et
son test sur les 10 % finaux. Les découpes, en octets, sont inchangées.
Ces passages ont servi aux expériences précédentes. Aucun choix selon
les résultats du test. Pas d'actualisation des poids pendant le test.

Neuf sources simultanées : le 5-gramme de MT-06, les fréquences sur
les 6, 8, 12 et 16 derniers octets et les quatre contextes linguistiques
de MT-10, y compris le préfixe isolé. Pour chacun des huit contextes
complémentaires et N occurrences, combiner N parts de sa distribution
et une part du 5-gramme. Retour au 5-gramme si la clé est inconnue ou
la projection vide. Comparer les quatre distributions linguistiques
projetées au rang 64 aux mêmes distributions fréquentielles directes.

Les poids sont ajustés sans gradient par 32 itérations de l'algorithme
espérance-maximisation (EM) pour un mélange de distributions fixes.
Mélange global initialement uniforme, une pseudo-observation uniforme
par mise à jour au total. Mélange local initialisé par le global, avec
256 pseudo-observations réparties selon les poids globaux. Une classe
sans historique de validation conserve les poids globaux.

60 classes causales, produit de trois indices :
- plus long contexte brut parmi 6, 8, 12, 16 octets avec au moins deux
  occurrences dans les données d'apprentissage, ou aucun ;
- nombre de lettres déjà terminées du mot courant, 0, 1–2, 3–5 ou 6 et plus ;
- occurrences du contexte incluant les deux mots précédents, 0, 1–3 ou 4 et plus.

Comparer global et local en versions spectrale et fréquentielle. Ajouter
un témoin limité au 5-gramme et aux quatre contextes bruts avec leurs
cinq classes de longueur, et une sélection dure de la source au plus
grand poids spectral local, départage par ordre de la liste ci-dessus.

Critère principal descriptif : la version spectrale locale doit battre
le mélange spectral global sur au moins sept livres sur huit et en
moyenne pondérée par octet. Tester séparément l'apport spectral contre
la version locale fréquentielle avec le même seuil. Rapporter les deux
groupes de quatre livres, les autres témoins, le choix dominant par
position et les poids moyens. Contrôler les différences par blocs de
1 024 cibles sans traiter ces blocs comme des répétitions indépendantes.
