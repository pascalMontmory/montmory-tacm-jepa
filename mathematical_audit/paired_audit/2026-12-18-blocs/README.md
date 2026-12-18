# 18 décembre 2026 · Combien de blocs défectueux ?

## Contre-exemple et correction

Un bloc réunit les quatre interventions depuis zéro, commandes a = ±1 sur chacun de deux fonds. Sur l'axe fixé, le déplacement vaut x = a g(fond)/4. Avant calcul on exige a x ≥ 1 partout et, à commande fixée, un écart absolu entre fonds ≤ 1/4. Cette tolérance en unités du monde jouet est un choix de test. Elle vise la dépendance au fond que la marge seule laissait passer au cycle précédent.

Avec les gains (4,4) et (−4,−4), quatre cellules échouent dans le second bloc. Même en plafonnant leur nombre à deux, employer B = 2 ferait prédire zéro risque après un tirage. Le risque uniforme vaut 1/2. Le gain (4,6) illustre la réciproque manquante, avec zéro erreur directionnelle et un bloc défectueux.

## Preuve

[Extension](Lower.inc) compilée dans [Combined.lean](Combined.lean) après le fichier Count.lean inchangé. Pour toute histoire Safe avec n blocs restants, défauts D fixes, politique normalisée sur le reste non vide et poids individuels ≥ ε/n, 0 ≤ ε ≤ 1, B ≤ |D|, la masse des chemins sans détection sur k tirages supplémentaires est comprise entre zéro et

- ∏ pour t de 0 à k−1 de (1 − εB/(n−t)) si k+B ≤ n,
- zéro sinon.

compare_budget compare les produits sur le domaine où les facteurs restent positifs ou nuls. lower_bound traite aussi la zone n−|D| < k ≤ n−B par la coupure exacte. from_cells applique le résultat avec B = ⌈m/4⌉ si m minore la somme des erreurs directionnelles, au plus quatre par bloc et aucune hors de D. La décomposition de la somme sur D et son complément donne m ≤ 4|D|. Ce minorant peut être nul pour des violations de fond seules. Il doit être justifié indépendamment pour interpréter le risque avant tirage. La preuve ne fournit aucune estimation de prévalence.

## Vérification CPU

[blocks.py](blocks.py) fixe six blocs, dont trois mauvais, et contrôle leurs étiquettes contre une liste explicite. Pour les 720 permutations, ε dans {0, 1/4, 1/2, 1}, le mélange est construit par comptage de tickets uniformes et de tickets concentrés sur un indice dépendant de l'ordre passé. Parcours exhaustif sans remise, y compris les branches saines de poids nul. Critères exacts avant exécution sur chaque reste non vide visité, somme 1 et plancher respecté. Pour k de 0 à 6 et B de 0 à 3, aucune violation admise. À ε = 1 on exige en plus l'égalité avec C(3,k)/C(6,k), contrôle indépendant par dénombrement. [Sortie brute](blocks.txt) de 46 080 nœuds et 80 640 comparaisons sans écart. Ces comparaisons partagent des chemins. Aucun générateur aléatoire ni entraînement testé.

Rejeu depuis la racine avec Python 3.11.2, Lean 4.8.0 et mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac. [Sept audits d'axiomes](lean.log) avec seulement propext, Classical.choice et Quot.sound.

```bash
export MATHLIB_DIR=/chemin/vers/le/projet/mathlib/compilé
bash mathematical_audit/paired_audit/2026-12-18-blocs/replay.sh
```

## Veille primaire du 18 décembre 2026

- [Junhan Sun](https://davidsunok.github.io/) présente SADL et INTACT. [X](https://x.com/DavidSunok47) inaccessible via l'outil. L'annonce attribuée au 13 décembre reste non authentifiée ici. [Open Solved JEPA](https://github.com/vanwayplus/open_solved_jepa) relève d'un autre compte.
- [SADL v1 du 16 novembre 2026](https://arxiv.org/abs/2611.21596v1), [code officiel](https://github.com/zju3dv/SADL), référence locale dc19e23. La réduction d'effondrement rapportée dépend du protocole et du critère, voir [lecture des tableaux](../../../evidence/review.md). [INTACT v2 du 3 décembre 2026](https://arxiv.org/abs/2607.26056v2), [code](https://github.com/zju3dv/INTACT-JEPA), référence antérieure f090746. Le contrôle direct annoncé concerne quatre tâches.
- [I-JEPA v3 du 13 avril 2023](https://arxiv.org/abs/2301.08243v3) prédit des représentations de régions masquées. [LeJEPA v3 du 14 novembre 2025](https://arxiv.org/abs/2511.08544v3) étudie la régularisation distributionnelle. Ces objectifs ne donnent pas à eux seuls les hypothèses physiques de notre test.
- [Chen v1 du 16 décembre 2026](https://arxiv.org/abs/2612.26987v1) et [code Lean](https://github.com/jsmy-CTH/why-jepa-can-fail) traitent de contre-exemples aux minima globaux. Deux autres dépôts repérés précisent le périmètre de la concurrence. [Learning order](https://github.com/davidcagoh/jepa-learning-order) annonce Lean et mathlib 4.28.0 pour l'ordre d'apprentissage d'un JEPA linéaire en flot de gradient à petite initialisation. [SIGReg–VFE](https://github.com/FabioArnez/sigreg-vfe-correspondence-lean) annonce Lean et mathlib 4.32.0 et signale un axiome supplémentaire de Hadamard pour gapII_nonpos_matrix. Aucun de ces descriptifs ne revendique la borne adaptative étudiée ici. Recherche non exhaustive.

Pages de code consultées sans épinglage de leur tête. Les révisions historiques indiquées viennent du dépôt local. Aucun résultat externe reproduit ou recompilé dans ce cycle.
