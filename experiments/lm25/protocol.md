# LM-25 · Protocole fixé avant calcul, 21 décembre 2026

Pilote CPU sur le SmolLM2-135M gelé de LM-07. Cent expressions
(a ± b) ± c. Chaque paire (intermédiaire, résultat) de chiffres apparaît
une fois. On tire a uniformément, les deux opérations sont déterminées
par les écarts signés (addition si nul). Graine 25 puis permutation.
Aucun corrigé dans les entrées. Pas de sélection de coefficients sur le test.

Deux décisions libres, chacune parmi les dix chiffres. Le reste de la
solution est imposé, y compris la recopie du premier chiffre. On garde
trois branches au premier niveau puis une au second. Somme sur les deux
chiffres des log-probabilités sur vocabulaire complet, sans compter les
jetons imposés. Départage lexicographique croissant. Même arbre de scores
précalculé pour tous, y compris les branches ensuite élaguées.

- Brut, score du modèle sans amorce évaluative.
- Mémoire, ajout de 0,1 log Q, avec le lissage de LM-08 (deux jetons
  précédents). Q est construit avec les solutions du brut aux questions
  antérieures, sans correction, à partir d'une table vide.
- Contraste, ajout de 0,25 (log P excellent − log P wrong).
- Hybride, les deux ajouts.
- Témoins, substitution de deux groupes neutres au contraste, avec et
  sans mémoire.

Critère principal descriptif, nombre de résultats finaux exacts strictement
supérieur pour l'hybride à chacun des trois autres bras et au témoin neutre
avec mémoire. Rapporter aussi les deux étapes correctes ensemble et les
victoires/défaites appariées. Pas de test iid sur ce flux à mémoire partagée.
Coût comparable en candidats, mesurer les passes par contexte séparément.
La recherche contrainte adapte le principe de Tan et al.
(https://arxiv.org/abs/2609.37041), sans prétendre reproduire MATH500.
