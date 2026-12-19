# LM-13 · Protocole avant mesure

Même modèle et quatre extraits LM-11, 9 têtes et positions 384 à 511 du
bloc 30. Garder la position 0 et les positions 353 à t exactes. Partager
sur le préfixe 1 à 352 la somme des poids non normalisés et leur somme
pondérée des valeurs. Prendre uniquement la première requête de chaque
groupe consécutif de 2, 4 ou 8 pour calculer ces deux sommes. Aucun accès
à une requête future. Comparer à l'attention dense float64 après projections
float32. Vérifier également l'identité au groupe de taille 1.

Mesurer l'erreur relative L2 des sorties d'attention par extrait et par tête,
et la fraction de produits QK et AV évitée sur les paires visibles. Retenir
pour chronométrage si ≥ 10 % des produits évités, erreur globale ≤ 1 %
sur chacun des quatre extraits et ≤ 5 % pour chaque tête de chaque extrait.

Diagnostic à masse exacte. Si a est la masse du préfixe et f sa valeur
moyenne conditionnelle, l'erreur quadratique d'un représentant c est
a²(f−c)² par coordonnée. Pondérer les requêtes de chaque groupe par a²
pour calculer le minimum possible, la moyenne pondérée des f. Comparer
avec le choix de la première requête à masse exacte. Ces témoins utilisent
les scores denses et ne sont pas des algorithmes causaux de remplacement.
Vérifier la décomposition de l'erreur à 1e-10 près (tolérances relative et
absolue). La borne concerne la famille à masse exacte seulement.
