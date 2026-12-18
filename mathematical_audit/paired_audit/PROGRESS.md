# Reprise au 18 décembre 2026

Lean 4.8.0, mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac. Cinq déclarations
contrôlées par #print axioms, dont la borne récursive et l'obstruction par
collision. Calcul exact sur petite banque dans tools/check.py. À prouver ensuite
le dénombrement sans remise sur histoires accessibles, puis la validité d'un
protocole de test réalisable. Relecture contradictoire à effectuer.

## 18 décembre 2026 · Sans remise

[Count.lean et contrôles](2026-12-18-sans-remise/README.md). counts, limit, cutoff et product_bound compilés avec propext, Quot.sound et Classical.choice. Produit atteint au pire dans 3 072 cas exacts. La marge seule laisse passer un gain dépendant du fond. Suite : audit de blocs complets, application à un minorant B et contrôle de la politique réalisée. Relecture indépendante encore ouverte.

## 18 décembre 2026 · Minorant et blocs

[Rejeu vérifié](2026-12-18-blocs/README.md). compare_budget, lower_bound et from_cells compilés avec propext, Classical.choice et Quot.sound. Quatre erreurs concentrées réfutent le comptage naïf. 80 640 contrôles exacts passent avec le bon minorant. Prochaine obligation : prouver Policy pour le mélange par tickets au-delà des six blocs énumérés. Relecture indépendante ouverte.

## 18 décembre 2026 · Tickets

[Rejeu et veille](2026-12-18-tickets/README.md). total_tickets, ticket_policy, indexed_policy et indexed_bound compilés avec propext, Classical.choice et Quot.sound. Un indice périmé peut perdre la moitié de la masse. 14 300 lois valides vérifiées. Reste à établir le lien entre défaut physique et information sur la cible future. Relecture indépendante ouverte.

## 18 décembre 2026 · Collisions entre classes

[Rejeu et veille](2026-12-18-collisions/README.md). error_floor, clash_cap et semantic_bound compilés avec les seuls propext, Classical.choice et Quot.sound. Sur banque binaire étiquetée, toute borne inférieure de l'erreur optimale en nombre d'états minore les collisions croisées. Le fond fixé échoue dans 14 cas sur 256. Prochaine obligation, traiter la proximité avec marge explicite et chercher un contre-exemple sans marge. Relecture indépendante ouverte.

## 18 décembre 2026 · Proximité et marge

[Rejeu et veille](2026-12-18-proximite/README.md). Sept nouvelles déclarations
dont margin_iff_cover et margin_bound compilées avec propext, Classical.choice
et Quot.sound. Sur 4 096 banques, 4 048 surestimations par comptage brut,
aucun désaccord des minima. La proximité ne garantit aucune erreur de signe.
Prochaine obligation, dériver B d'un ensemble de paires disjointes avec
incertitude certifiée sur les distances. Relecture indépendante ouverte.

## 18 décembre 2026 · Couplage robuste

[Rejeu et veille](2026-12-18-appariement/README.md). sound_edges,
matching_floor, observable_bound et hidden_conflict compilés avec propext,
Classical.choice et Quot.sound. Le couplage donne B sous incertitude bornée.
Quatre banques sur 625 imposent une violation sans arête certaine.
Formaliser un tirage sur triplets disjoints qui détecte ce cas et séparer
son coût du tirage par paires. Relecture indépendante ouverte.
