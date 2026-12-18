# AB-16 à AB-19 · Portée des preuves Lean

[Source](Learned.lean) · [Reçu du contrôle intégral des .lean](../../evidence/lean-ab19/audit.json)

**English summary.** Lean checks algebraic properties of latent errors,
conditional accuracy, compensating scales and the anchor loss. The gate can
be off despite 37.5% classification errors. The model training runs, scores,
numerical eigenproblems and confidence intervals are checked separately in Python.

| Étude | Énoncé formel | Limite |
|---|---|---|
| [AB-16](../../experiments/world_ab16/) | scaled_mse multiplie l'erreur quadratique moyenne par le carré du facteur d'échelle commun | Aucun énoncé de convergence |
| [AB-17](../../experiments/world_ab17/) | future_accuracy et ceiling donnent la formule affine et le plafond de 90 % | L'interprétation suppose une inversion indépendante de probabilité 10 % |
| [AB-18](../../experiments/world_ab18/) | compensate et overlap vérifient la compensation d'une coordonnée et l'ambiguïté sous bruit borné | Aucune validation du spectre appris ou du bruit gaussien |
| [AB-19](../../experiments/world_ab19/) | inactive, errors_cost, bank_bound et pilot_budgets relient perte, erreurs et seuil | Une perte de banque ne garantit pas la généralisation |

Pour une probabilité p strictement positive affectée à la classe observée,
chaque p ≤ 1/2 contribue au moins log 2 à la somme des pertes. Lorsque
la pénalité s'annule, la somme de ces contributions minimales est au
plus n fois le seuil. Pour n positif, diviser cette inégalité par n log 2
donne une proportion maximale d'environ 46,9 % au seuil du pilote. Le
contre-exemple exact à 37,5 % utilise deux groupes de probabilités.
La preuve compare des produits rationnels par monotonie du logarithme.
Les fréquences empiriques des réseaux entraînés restent des mesures.

## Vérification

Depuis la racine dans une copie, utiliser Lean 4.8.0 et le projet Lake
décrit dans les [prérequis](../../evidence/lean-20261218/README.md).
Le script écrit son reçu à côté de lui. Les 16 fichiers autonomes incluent
des versions cumulatives, avec 105 occurrences pour 94 noms distincts.

```bash
cp evidence/lean-20261218/check.py evidence/lean-ab19/check.py
python3 evidence/lean-ab19/check.py
git diff --exit-code -- evidence/lean-ab19/audit.json
bash mathematical_audit/paired_audit/2026-12-18-collisions/replay.sh
bash mathematical_audit/paired_audit/2026-12-18-proximite/replay.sh
```

Les deux extensions .inc sont assemblées puis compilées à part. Leurs
déclarations ne sont pas ajoutées au total des fichiers autonomes.
