# MT-10 · Plan avant calcul, 21 décembre 2026

Prédire les octets UTF-8 sur les quatre livres et découpes de MT-06.
Conserver sa distribution de départ (5-gramme lissé). Aucune mise à jour
des comptes d'apprentissage après les 80 premiers pour cent. Choisir les
paramètres sur les 10 % suivants et publier les scores des 10 % finaux
pour chaque livre, sans ajustement sur le test. Les passages ont déjà
servi aux études précédentes. Pas d'entraînement par gradient.

Quatre niveaux successifs de contexte causal, en conservant la casse :
1. les six derniers caractères Unicode terminés ;
2. le préfixe du mot en cours et son dernier séparateur ;
3. le dernier mot terminé, les caractères qui le séparent du mot en
   cours et le préfixe courant ;
4. les deux derniers mots terminés avec les séparateurs et le préfixe.

Un mot est une suite de lettres Unicode. Conserver à chaque niveau les
octets déjà lus d'un caractère UTF-8 incomplet. Les débuts sans historique
suffisant utilisent les éléments disponibles. Compter les successeurs
de chaque contexte. Pour la variante spectrale, déplier chaque tenseur de
comptages selon l'axe du prochain octet. Prendre la racine carrée des
comptes, projeter les lignes sur les r premiers vecteurs singuliers droits,
élever au carré puis normaliser. Un seul rang r parmi 16, 32, 64 par
livre pour les quatre niveaux. La version fréquentielle normalise les
comptages directs, sans projection.

Au niveau j, donner au nouveau modèle le poids N/(N+a) pour N occurrences
du contexte en apprentissage, le reste à la distribution précédente.
Si le contexte ou la projection est vide, reprendre la distribution
précédente. Même a pour tous les niveaux, parmi 0,3, 1, 3, 10, 30, 100.
Troisième bras, mêmes quatre interpolations avec les contextes bruts
de 6, 8, 12, 16 octets et les fréquences directes. Choisir par bras et
par livre le minimum de bits par octet sur validation après les quatre
niveaux. Départager par rang puis a croissant. Conserver ces réglages
pour mesurer les niveaux intermédiaires sur le test.

Faisabilité si la hiérarchie spectrale dépasse le 5-gramme sur chaque
livre. Avantage propre si elle dépasse aussi la même hiérarchie sans
projection sur chaque livre. Rapporter le témoin à contexte long et
le taux de couverture des contextes. Ces comparaisons portent sur la
prédiction, sans égalité de mémoire ni de temps.
