# LM-12 · Protocole avant mesure

Reprendre les quatre extraits, têtes, requêtes, ancres, blocs de 16
et budgets de LM-11. Remplacer les extrêmes par une analyse en composantes
principales des 352 clés candidates après RoPE, centrées par groupe KV.
Aucune clé future pour les requêtes 384 à 511. Rangs 8, 16, 32, 48 sur 64.
Pour chaque clé, produit partiel dans ce sous-espace et majoration du reste
par le produit des normes résiduelles. Additionner les exponentielles des
majorants par bloc puis appliquer le même tri et le même seuil que LM-11.
Comparer aussi à la même décomposition sans rotation (premiers canaux).

Vérifier sur les scores denses les majorants et les erreurs par coordonnée,
tolérance absolue 1e-10 en float64. Comparer les retraits bruts aux témoins
de LM-11. Compter les multiplications des produits partiels, du produit
des normes, des projections et du terme moyen. Recalcul dense des scores
conservés. Afficher aussi une estimation favorable sans coût de préparation.
Seuil pour chronométrer une variante, économie nette de 10 % dans chacun
des quatre extraits à 1 % de masse. Budget secondaire de 5 %.
Ces comptes excluent la décomposition matricielle, la construction des
normes, les exponentielles, le tri, la mémoire et le passage arrière.
