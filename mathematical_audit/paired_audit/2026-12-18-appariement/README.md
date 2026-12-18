# 18 décembre 2026 · Couplage avec codes incertains

[Plan préalable](protocol.md) · [Contre-exemples](adversary.py) · [Contrôle](check.py) · [Sortie brute](check.log) · [Lean](Match.inc) · [Axiomes](lean.log)

## Ce que certifie une banque mesurée

Deux classes étiquetées séparément, banque fixe, observations wᵢ et codes réels zᵢ dans un même espace métrique. Supposer simultanément d(zᵢ,wᵢ) ≤ rᵢ. Avec m > 0, retenir les paires croisées telles que

    rᵢ + d(wᵢ,wⱼ) + rⱼ < 2m.

Avant preuve, pour m=1, rayons 1/2, observations 0 et 1,5, déplacer les extrémités vers l'extérieur donne une distance 2,5. Même avec observations 0 et 1, on atteint 2 et le score x−1/2 respecte les deux marges. La première tentative avec distance observée 0,5 échouait car le maximum réel vaut 1,5. Enfin deux négatifs et un positif tous en 0 donnent deux arêtes et une seule violation pour le score constant −1.

- `sound_edges` applique deux fois l'inégalité triangulaire. Chaque paire retenue figure dans le [graphe de proximité réel](../2026-12-18-proximite/README.md).
- `matching_floor` donne B = |M| pour tout couplage M de ces paires. Chaque lecteur 1-Lipschitz viole au moins B marges. On affecte chaque paire à son extrémité négative si elle viole la marge, sinon à la positive. L'injectivité de chaque projection empêche un double comptage. Le couplage peut être sous-optimal.
- `observable_bound` applique les [tickets](../2026-12-18-tickets/README.md) au graphe mesuré lui-même. Pour ce seul risque, tout sous-ensemble de B arêtes suffit. Après une histoire sûre avec n paires restantes et k ≤ n, le risque de manquer les arêtes certifiées vaut au plus le produit des 1 − (a/b) B/(n−t), 0 ≤ t < k, et zéro si k+B > n. Le résultat est conditionnel à la banque fixe. Si M est déjà connu on dispose directement des témoins. Pour dimensionner un audit avant observation, il faut justifier B séparément ou annoncer un risque sous hypothèse. Un tirage sans détection ne prouve aucune utilité.

## Limite découverte par énumération

Pour 625 banques et 81 perturbations par banque, le calcul entier en demi-unités oppose l'énumération des couplages observés à celle des 16 couvertures possibles du graphe réel. Sur 50 625 cas, aucune fausse arête et aucun dépassement. Mais dans **4 banques sur 625**, le couplage certifié est vide et le minimum réel sur les perturbations est 1.

Par exemple, négatifs observés en 0 et 2, positifs en 1 et 1. Chaque borne de distance vaut 2. Pour un positif réel t ≤ 1, le négatif gauche est à distance au plus 1,5. Pour t ≥ 1, le droit est à distance au plus 1,5. Lean vérifie cette alternative sur les réels en demi-unités dans `hidden_conflict`. Le minimum 1 est atteint avec négatifs −0,5 et 2,5 et positifs 1,5 et 1,5, via le score x−0,5. Les autres cas permutent les indices ou les classes. Chaque arête peut disparaître séparément, mais elles ne peuvent disparaître ensemble. Cela suggère un audit par triplets disjoints. Cette géométrie utilise la droite.

Aucun rayon empirique calibré ici. Les échecs de marge restent compatibles avec une lecture de signe parfaite. Aucune conclusion sur les gradients ou la généralisation des modèles AB.

## Rejeu CPU

Depuis la racine, lancer `bash mathematical_audit/paired_audit/2026-12-18-appariement/replay.sh`. Le script assemble temporairement les deux preuves antérieures et l'extension, appelle le lanceur Lean local et compare les deux journaux. Les 22 déclarations dont quatre nouvelles utilisent uniquement propext, Classical.choice et Quot.sound.

## Veille du 18 décembre 2026

- [Junhan Sun](https://davidsunok.github.io/) présente SADL et INTACT. [X du 13 décembre](https://x.com/DavidSunok47/status/2132123317746499813) inaccessible directement, [miroir secondaire](https://www.teapawt.org/DavidSunok47/status/2132123317746499813) et [profil GitHub](https://github.com/DavidSunok) partiellement chargé. Aucun lien primaire vérifié entre l'annonce multimodale et un nouvel article ou code.
- [SADL v1 du 16 novembre 2026](https://arxiv.org/abs/2611.21596) rapporte 50 % puis 0 % d'effondrement sur dix graines dans ses tests LeWM et INTACT. [Code SADL](https://github.com/zju3dv/SADL). [INTACT v2 du 3 décembre 2026](https://arxiv.org/abs/2607.26056) rapporte 95,61 % de succès macro direct sur quatre tâches. [Code INTACT](https://github.com/zju3dv/INTACT-JEPA). Scores des auteurs, aucune reproduction de ces expériences ce cycle.
- [I-JEPA v3 du 13 avril 2023](https://arxiv.org/abs/2301.08243) et [LeJEPA v3 du 14 novembre 2025](https://arxiv.org/abs/2511.08544) décrivent la prédiction de représentations et, pour LeJEPA, leur régularisation. Ces textes ne fournissent pas les rayons de cet audit.
- [Chen v1 du 16 décembre 2026](https://arxiv.org/abs/2612.26987) traite des optima de modèles particuliers. Son [dépôt étendu](https://github.com/jsmy-CTH/why-jepa-can-fail) traite aussi de sensibilité du décodeur aux théorèmes 4 et 5. [Learning order, Lean 4.28.0](https://github.com/davidcagoh/jepa-learning-order) signale deux admissions auxiliaires. [SIGReg–VFE, Lean 4.32.0](https://github.com/FabioArnez/sigreg-vfe-correspondence-lean) déclare un axiome de Hadamard pour la version matricielle et laisse hors preuve le taux à taille finie. Dépôts consultés sans épinglage distant ni compilation concurrente.
