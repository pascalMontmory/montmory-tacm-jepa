# 18 décembre 2026 · Paires proches et violations de marge

[Plan](protocol.md) · [Calcul](check.py) · [Sortie CPU](check.log) · [Preuve](Near.inc) · [Axiomes](lean.log)

## Trois contre-exemples avant la preuve

Sur la droite, avec marge 1, les négatifs doivent obtenir un score ≤ −1 et les positifs ≥ 1. Le score est 1-Lipschitz. On compte les indices même lorsque leurs codes se répètent.

- Pour X=(0,0,3) et Y=(2,2,2), trois paires sont à distance < 2. Sacrifier le seul négatif en 3 suffit. Le score min(1,x−1) convient.
- Pour X=(0,0,0) et Y=(2,2,2), le même score satisfait toutes les contraintes. Le seuil fermé ≤ 2 compterait neuf conflits.
- Pour X=(0,0,0) et Y=(1,1,1), neuf conflits de marge coexistent avec une classification parfaite par le signe de x−1/2. Même la contrainte de pente seule ne suffit donc pas.

## Équivalence et tirage

Pour une banque fixe à deux classes X et Y dans un espace métrique, relier i et j de classes opposées si d(zᵢ,zⱼ) < 2m. Fixer m > 0 avant l'audit. Pour une pente maximale L > 0 et une marge γ, diviser le score par L et prendre m=γ/L. Cette normalisation est mathématique, Lean traite directement la pente 1. La condition unilatérale `UnitSlope` vaut pour tout couple ordonné, donc dans les deux sens.

**Le minimum E de violations de marge égale le nombre minimal de sommets couvrant toutes les arêtes.** Lean prouve l'équivalence pour chaque budget entier r dans `margin_iff_cover`.

1. Chaque arête touche au moins une violation, sinon les scores diffèrent d'au moins 2m (`necessary`).
2. Retirer les sommets d'une couverture. Pour les positifs restants S, prendre le maximum de −m et des fonctions x ↦ m − d(x,zⱼ) pour j dans S. Ce score est 1-Lipschitz, même si S est vide. Il satisfait tous les sommets conservés (`cones`, `sufficient`).

Pour C arêtes, **E ≤ C ≤ max(|X|,|Y|) E**. Les lignes incidentes couvrent le graphe et chaque violation couvre au plus le plus grand effectif de classe (`margin_floor`, `margin_cap`). Avec B ≤ E certifié pour tous les lecteurs admissibles, `margin_bound` reprend les [tickets](../2026-12-18-tickets/README.md) après toute histoire accessible sans détection. Sur n paires restantes et k tirages sans remise, le risque de manquer toutes les arêtes est borné par le produit des 1 − (a/b) B/(n−t) pour t de 0 à k−1 si k+B ≤ n, et par zéro au-delà pour k ≤ n. La banque et le seuil doivent rester fixes. Une mauvaise sonde isolée ne certifie pas B.

## Contrôles et portée

Les 4 096 banques donnent 4 048 cas où C > E. Les 41 scores discrets et l'énumération indépendante des couvertures donnent toujours le même minimum. Les 91 086 couvertures passent aussi le contrôle constructif. Ces calculs finis complètent la preuve pour scores réels.

Sur les [huit états précédents](../2026-12-18-collisions/README.md), avec m=1/4, distance euclidienne, arithmétique rationnelle sur distances au carré, on obtient les valeurs suivantes.

| Code | Égalités croisées | C | E |
|---|---:|---:|---:|
| E3r = (A₁+2B₁)/√5 | 0 | 0 | 0 |
| E4 = (A₁,A₂B₁) | 4 | 4 | 4 |
| (E4,B₁/8) | 0 | 4 | 4 |

La dernière coordonnée révèle exactement B₁ par son signe. Elle laisse pourtant quatre arêtes disjointes à distance 1/4. Le risque de manquer ces arêtes conserve donc les plafonds précédents de 1/26 à huit tirages uniformes et 1/20 à douze tirages avec a/b=1/2. Ce diagnostic mesure une difficulté de lecture à échelle fixée. Il ne prouve ni perte d'information, ni erreur future, ni généralisation à un JEPA entraîné. Le choix de l'échelle physique reste ouvert.

Rejeu depuis la racine sur CPU avec Python 3.11.2, Lean 4.8.0 et mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac. Le script assemble temporairement les tickets et la preuve, compare les deux journaux et contrôle les 18 listes d'axiomes, dont sept nouvelles. Seuls propext, Classical.choice et Quot.sound apparaissent.

```bash
bash mathematical_audit/paired_audit/2026-12-18-proximite/replay.sh
```

## Veille publique du 18 décembre 2026

- [Junhan Sun](https://davidsunok.github.io/) et [profil GitHub](https://github.com/DavidSunok) consultés. [Original X attribué au 13 décembre](https://x.com/DavidSunok47/status/2132123317746499813) inaccessible, [copie secondaire du 14](https://github.com/hhxpoint/solved-jepa). Aucun article ni code multimodal relié de façon vérifiable à cette annonce dans les pages consultées.
- [SADL v1, 16 novembre 2026](https://arxiv.org/abs/2611.21596) rapporte une baisse de 50 % à 0 % d'effondrement sur dix graines dans ses expériences LeWM et INTACT. [Code officiel](https://github.com/zju3dv/SADL), copie locale dc19e23 du 16 décembre. [INTACT v2, 3 décembre 2026](https://arxiv.org/abs/2607.26056) rapporte 95,61 % de succès macro direct sur quatre tâches, [dépôt officiel](https://github.com/zju3dv/INTACT-JEPA). Aucun de ces scores n'a été reproduit ici.
- [I-JEPA v3, 13 avril 2023](https://arxiv.org/abs/2301.08243) et [LeJEPA v3, 14 novembre 2025](https://arxiv.org/abs/2511.08544) traitent de prédiction latente et de régularisation. Le code LeJEPA gelé est c293d29 du 25 janvier 2026. Ces objectifs ne fixent pas la marge de cet audit.
- [Chen v1, 16 décembre 2026](https://arxiv.org/abs/2612.26987) étudie la perte de la variable utile aux optima de modèles précis. Le [dépôt étendu](https://github.com/jsmy-CTH/why-jepa-can-fail) annonce sous Lean 4.24.0 des bornes de sensibilité du décodeur et un exemple SADL à quatre états (théorème 10). Distinguer cette extension du texte v1. [Learning order](https://github.com/davidcagoh/jepa-learning-order) signale deux admissions dans bernoulli_laurent_bound sous Lean 4.28.0. [SIGReg–VFE](https://github.com/FabioArnez/sigreg-vfe-correspondence-lean) déclare sous Lean 4.32.0 un axiome de Hadamard pour gapII_nonpos_matrix et exclut le taux à taille finie. Informations des dépôts consultés, sans compilation externe ni épinglage des versions distantes.
