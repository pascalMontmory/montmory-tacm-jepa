# MT-01 · Plan du 21 décembre 2026

Apprentissage sans gradient d'une relation entre mot binaire et classe
finale (reste modulo cinq). Reprise du test de couverture envisagé pour
LM-27 dans une série autonome, sans dépendance au code LM ou JEPA.

20 permutations du même ensemble de 255 mots de longueur 0 à 7, graines
2700 à 2719. Lire les 26, 64, 128, 191 puis 255 premiers exemples de
chaque permutation. Une seule classe par mot. Le mot vide peut manquer.
À chaque arrêt, mesurer séparément l'exactitude sur les mots courts
masqués, les 256 mots de longueur huit et 1 024 mots par longueur 16,
32 et 64 (graine 2600 comme LM-26).

Méthode principale, matrices de Hankel avec classe uniforme pour les
inconnues et mise à jour incrémentale de la matrice de Gram. Extraire
au plus cinq composantes aux arrêts. Comparer à une SVD par lots sur
les mêmes observations. Variante complémentaire, 40 projections au rang
cinq sur les trois matrices juxtaposées, moyenne des occurrences du même
mot, projection sur le simplexe puis réinjection des données observées.
Aucun réglage sur les tests. La variante recalcule la complétion aux arrêts.

Succès par flux si chaque longueur externe atteint au moins 99 %.
Seuil de robustesse descriptif fixé à 18 succès sur 20 par couverture.
Contrôle positif obligatoire à 255. Rapporter les échecs et les désaccords
entre lots et flux. Les répétitions partagent les mêmes tests.
