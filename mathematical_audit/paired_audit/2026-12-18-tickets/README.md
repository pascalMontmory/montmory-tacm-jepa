# 18 décembre 2026 · Tirage adaptatif par tickets

## Test hostile avant preuve

Dans [test.py](test.py), après retrait de 0 il ne reste que 1. Avec ε = 1/2, continuer de favoriser 0 donne les tickets [1,0]. La somme sur le reste vaut 1/2 malgré le respect du plancher. Une telle perte de masse peut faire croire à une détection. Le test exige cette rupture puis, pour chaque taille de 1 à 25, chaque choix valide et chaque fraction a/b avec 0 ≤ a ≤ b ≤ 8 et b positif, compare les fréquences d'une liste explicite à la formule entière, impose somme 1 et plancher ε/n. [14 300 lois exactes](test.log) passent sans tolérance, fractions équivalentes incluses.

## Résultat Lean

[Extension](Tickets.inc) de la [preuve sur blocs](../2026-12-18-blocs/README.md). Pour n blocs restants, chaque bloc reçoit a tickets et le bloc choisi reçoit en plus (b−a)n tickets. Si ce bloc appartient au reste, total_tickets donne bn et ticket_policy vérifie positivité, normalisation et plancher a/(bn) sur toute histoire Safe avec reste non vide. Le noyau est évalué uniquement sur le reste.

indexed_policy garantit l'appartenance par réduction d'un score naturel arbitraire de l'histoire modulo la longueur d'une liste du reste. Il suffit que cette longueur soit n et que ses éléments soient dans le reste. Les éventuels doublons dans cette liste affectent le choix favorisé uniquement. Les tickets de base portent sur l'ensemble sans doublons. Le choix de secours au vide ne participe à aucun tirage. Lean stocke le passé en ordre inverse, donc pour imiter blocks.py on calcule son score après inversion.

indexed_bound donne directement, pour D fixe inclus dans la banque et B ≤ |D|, une masse de non-détection entre 0 et le produit des facteurs 1 − (a/b)B/(n−t) pour 0 ≤ t < k si k+B ≤ n. Au-delà elle est nulle. Cela couvre les branches saines de poids nul. La preuve porte sur la loi mathématique. Elle ne certifie ni un générateur de tickets uniformes, ni la prévalence B, ni le sens physique de D.

Rejeu CPU depuis la racine avec Python 3.11.2, Lean 4.8.0 et mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac.

```bash
bash mathematical_audit/paired_audit/2026-12-18-tickets/replay.sh
```

Le script compare la concaténation à [Tickets.lean](Tickets.lean), recompile puis compare les deux journaux. [Onze audits](lean.log) avec seulement propext, Classical.choice et Quot.sound.

## Veille du 18 décembre 2026

- [Junhan Sun](https://davidsunok.github.io/) présente SADL et INTACT. La [copie du fil du 13 décembre 2026](https://teapaw.org/ylecun/status/2132212969824227661) permet de retrouver [l'identifiant du message sur X](https://x.com/DavidSunok47/status/2132123317746499813). Accès direct à X impossible ici. La copie attribue à Sun une annonce multimodale et une promesse d'ouverture du code. Je n'ai pu authentifier l'original ni rattacher une livraison vérifiable à cette annonce.
- [SADL v1, 16 novembre 2026](https://arxiv.org/abs/2611.21596v1) rapporte une réduction de l'effondrement sous ses critères sur dix graines, avec [code officiel](https://github.com/zju3dv/SADL). [INTACT v2, 3 décembre 2026](https://arxiv.org/abs/2607.26056v2) étudie le contrôle sans recherche sur quatre tâches, avec [code officiel](https://github.com/zju3dv/INTACT-JEPA). Ces deux prépublications précèdent l'annonce.
- [I-JEPA v3, 13 avril 2023](https://arxiv.org/abs/2301.08243v3) traite de prédiction de régions en espace latent et [LeJEPA v3, 14 novembre 2025](https://arxiv.org/abs/2511.08544v3) de régularisation des représentations. Aucun de ces objectifs ne fournit directement un minorant du nombre de blocs physiques défectueux.
- [Chen v1, 16 décembre 2026](https://arxiv.org/abs/2612.26987v1) et [code Lean](https://github.com/jsmy-CTH/why-jepa-can-fail) donnent des contre-exemples finis aux optima globaux. [Learning order](https://github.com/davidcagoh/jepa-learning-order) cible l'ordre d'apprentissage à petite initialisation et [SIGReg–VFE](https://github.com/FabioArnez/sigreg-vfe-correspondence-lean) la correspondance entre objectifs. Portées distinctes du tirage adaptatif. Dépôts consultés sans épinglage de leur tête. Veille non exhaustive, aucune compilation ou reproduction externe dans ce cycle.

Pour le rejeu, définir LEAN_PROJECT avec le chemin absolu du projet Lake
disposant de la version indiquée de mathlib compilée, et placer Lean dans PATH.
