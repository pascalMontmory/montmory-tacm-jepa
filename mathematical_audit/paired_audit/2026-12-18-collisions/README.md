# 18 décembre 2026 · De l'erreur de lecture aux paires détectables

[Protocole](protocol.md) · [Calcul CPU](check.py) · [Sortie brute](check.log) · [Preuve](Collision.inc) · [Axiomes](lean.log)

## Ce que manque un fond fixé

Dans le prolongement d'[AB‑14](../../semantic/README.md), on autorise ici l'accès au bit propre B₁ pour constituer la banque. Pour quatre fonds, coder les états négatifs par 0001 et les positifs par 1110 donne quatre changements sur quatre à fond fixé. Pourtant le meilleur lecteur se trompe sur deux états sur huit. Six paires de classes opposées ont le même code. Cette défaillance du contrôle à fond fixé touche 14 des 256 encodeurs binaires énumérés avant la preuve.

## Garantie conditionnelle

X et Y indexent les exemples négatifs et positifs d'une banque fixe, z est le code déterministe. Une paire de X × Y est défectueuse si ses deux codes coïncident. On compte les indices, même quand les codes se répètent. Pour E le minimum du nombre d'erreurs sur les lecteurs booléens du code et C le nombre de paires défectueuses,

**E ≤ C ≤ max(|X|, |Y|) E.**

- `error_floor` transfère toute borne B commune à tous les lecteurs. Le lecteur qui accepte les codes présents dans Y ne manque aucun positif. Chacun de ses faux positifs fournit au moins une paire distincte.
- `clash_cap` couvre les collisions par les lignes et colonnes des erreurs de n'importe quel lecteur. Prendre un lecteur optimal donne la seconde inégalité.
- `semantic_bound` applique directement [indexed_bound](../2026-12-18-tickets/README.md) avec n = |X| |Y|. Si tout lecteur commet au moins B erreurs, le risque de manquer toutes les collisions en k tirages vaut au plus ∏ pour 0 ≤ t < k de (1 − εB/(n−t)) tant que k+B ≤ n, puis zéro. Utiliser k ≤ n. Les paires sont retirées sans remise, leurs extrémités peuvent resservir.

Une sonde médiocre ne certifie pas B. La garantie sert aussi à tester l'hypothèse E ≥ B en rejetant sur absence de collision à budget fixé. Elle concerne la banque étiquetée, sans garantie de généralisation. Une collision suffit à réfuter la lecture parfaite, sans établir à elle seule une perte importante.

## Témoins et contrôle du risque

Pour les huit états uniformes (A₁,A₂,B₁) de signes indépendants, on énumère tous les lecteurs. E3r utilise A₁+2B₁, la division injective par √5 ne change aucune égalité. E4 utilise (A₁,A₂ B₁). Les deux changent à chaque inversion de B₁. E3r donne E=C=0 et E4 donne E=C=4. La précision optimale sur la cible future retournée indépendamment avec probabilité 1/10 vaut 0,9 − 0,8 E/8, soit 90 % et 50 %. Le bruit intervient après le calcul de E. Employer directement les erreurs futures donnerait déjà un faux minorant pour E3r.

Sur E4, une récursion rationnelle sur les sous-ensembles restants reconstruit les transitions paire par paire. La part 1−ε favorise une paire saine chaque fois que possible, oracle hostile. Les 28 valeurs coïncident avec la borne pour B=4. Premier risque ≤ 5 % à k=8 sous tirage uniforme (1/26), à k=12 pour ε=1/2 (1/20). Coupure à 13 dans les deux cas. Aucun entraînement. Sur codes continus, une perturbation injective peut supprimer toute égalité. Le passage à une tolérance exige une hypothèse sur le lecteur.

Rejeu depuis la racine avec Python 3.11.2, Lean 4.8.0 et mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac. Le script assemble temporairement les sources, compare les deux journaux et vérifie les 14 audits. Seuls propext, Classical.choice et Quot.sound apparaissent.

```bash
bash mathematical_audit/paired_audit/2026-12-18-collisions/replay.sh
```

## Veille publique du 18 décembre 2026

- [Page de Junhan Sun](https://davidsunok.github.io/) consultée. [Annonce attribuée au 13 décembre](https://x.com/DavidSunok47/status/2132123317746499813) inaccessible directement, [archive secondaire du 14](https://github.com/hhxpoint/solved-jepa). Aucun livrable multimodal authentifié dans les sources consultées.
- [SADL v1 du 16 novembre 2026](https://arxiv.org/abs/2611.21596v1) rapporte moins d'effondrement sur dix graines, [code officiel](https://github.com/zju3dv/SADL), copie locale dc19e23. [INTACT v2 du 3 décembre 2026](https://arxiv.org/abs/2607.26056v2) rapporte 95,61 % en mode direct sur quatre tâches, [code et résultats](https://github.com/zju3dv/INTACT-JEPA). Ces résultats annoncés précèdent le fil.
- [I-JEPA v3 du 13 avril 2023](https://arxiv.org/abs/2301.08243v3) vise la prédiction latente de régions. [LeJEPA v3 du 14 novembre 2025](https://arxiv.org/abs/2511.08544v3) traite de régularisation des représentations, copie locale du code c293d29. Ces objectifs ne donnent ici aucune valeur de B.
- [Chen v1 du 16 décembre 2026](https://arxiv.org/abs/2612.26987v1) et [dépôt Lean](https://github.com/jsmy-CTH/why-jepa-can-fail) présentent des contre-exemples aux optima globaux de modèles spécifiques. [Learning order](https://github.com/davidcagoh/jepa-learning-order) déclare sous Lean 4.28.0 deux preuves admises dans l'auxiliaire bernoulli_laurent_bound. [SIGReg–VFE](https://github.com/FabioArnez/sigreg-vfe-correspondence-lean) déclare sous Lean 4.32.0 un axiome de Hadamard pour la forme matricielle de Gap II et exclut le taux à taille finie. Ces statuts proviennent des README consultés, sans épinglage des têtes distantes ni compilation externe. Aucune reproduction des scores publiés ce cycle.
