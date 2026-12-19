# LM-11 · Protocole avant mesure

Question issue de LM-10. Peut-on borner la masse supprimée avant de former
tous les scores ? Même SmolLM2, quatre extraits LM-08 (512 premiers tokens
de chaque segment), 9 têtes du bloc 30, positions 384 à 511. Garder la
position 0 et les positions 353 à t. Regrouper les clés 1 à 352 par blocs
de 16 ou 32. Majorer chaque produit scalaire par les extrêmes des clés
après RoPE, en choisissant la borne selon le signe de chaque coordonnée
de la requête. Trier les majorants de masse non normalisée par ordre
croissant. Supprimer le plus long préfixe du tri dont la somme U satisfait
(1−ε)U ≤ εZ, Z étant la somme des exponentielles des scores des ancres.
Budgets 1 % (principal) et 5 % (sensibilité).

Comparer à la même règle avec les masses exactes de blocs, puis avec
le normalisateur complet connu (plafond pour ces blocs). Vérifier sur
les scores denses la masse supprimée et l'erreur par coordonnée sous la
borne de LM-10, tolérance 1e-10 en float64. Compter les scores évités
sur toutes les paires visibles des requêtes étudiées. Déduire aussi deux
produits par bloc pour les extrêmes. Retenir pour un essai chronométré
si économie nette ≥ 10 % à ε = 1 % dans les quatre extraits pour une
même taille. Ce compte ignore réductions, tri, mémoire et rétropropagation.
