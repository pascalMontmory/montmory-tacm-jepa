# AB-13 · Quand la répétition reste-t-elle informative ?

[Protocole avant calcul](protocol.md) · [Lean](Active.lean) · [Fractions exactes](exact.csv) · [Compilation](../../evidence/lean-ab13/audit.json)

**English summary.** With opposite commands, the chance of opposite responses
is at least 0.8 minus the drift cap if each error probability is at most 0.1.
These bounds must hold conditional on the past. With 256 pairs and 20% drift
cap, a fixed binary test detects the independent null with 94.10% probability
and at most 4.80% false alarms. Fresh fair hidden orientations allow exact
indistinguishability at 30% drift. No learned encoder was evaluated.

## Modèle et preuve

Les commandes +1 puis −1 portent sur le même contexte. Si F est le signe
initial de la règle, les réponses valent F(−1)^E₁ et −F(−1)^(D+E₂).
D indique une inversion entre commandes, E₁ et E₂ des erreurs.
Sous le modèle de réponse structurée, avant chaque paire et sachant le passé,
P(D=1) ≤ δ, P(Eᵢ=1) ≤ 0,1. Sous le nul, les réponses sont indépendantes
et équitables, y compris conditionnellement au passé.

Les réponses sont opposées si D+E₁+E₂ est pair. Les huit masses binaires
donnent q ≥ 0,8−δ par union des échecs (pair_floor). Cette borne est
atteinte avec les seuls événements 000, 001, 010, 100 de probabilités
0,8−δ, 0,1, 0,1, δ (extreme). Les erreurs peuvent donc être corrélées.

Le test déclare un défaut si le nombre de paires opposées est ≤ t.
Même si q varie, en conditionnant sur l'historique binaire on conserve
sa borne inférieure par moyenne conditionnelle. Sur cet arbre, la queue
basse décroît avec le compteur initial. Remplacer à chaque nœud la
probabilité de succès par son minimum majore donc le risque (decreasing,
adaptive_bound). Lean établit la récurrence finie. Le conditionnement
et son identification à une queue binomiale sont des arguments écrits.
Une loi iid extrême atteint la majoration.

## Résultats à 256 paires (512 réponses)

| Plafond δ | Seuil t | Fausse alerte maximale | Détection du nul |
|---:|---:|---:|---:|
| 0 % | 193 | 4,126 % | >99,999 % |
| 10 % | 166 | 4,310 % | >99,999 % |
| 20 % | 140 | 4,798 % | 94,100 % |
| 25 % | 127 | 4,765 % | 47,509 % |
| 30 % | 114 | 4,566 % | 4,566 % |

Chaque ligne suppose un plafond connu choisi avant observation. Test binaire
à horizon fixe, distinct des trois verdicts d'AB-11. À δ=0, le seuil 199
calibré sur des erreurs indépendantes (q=0,82) produit jusqu'à 20,24 %
de fausses alertes avec les erreurs disjointes. Si seules les marges sont
bornées, tirer une fois le triplet extrême et le conserver pour toutes les
paires donne 0 ou 256 succès. À δ=0,2 le risque au seuil 140 vaut alors 40 %.

## Limite et revue contradictoire

À δ=0,3, tirer F équitable indépendamment à chaque paire, indépendamment
du triplet et des contextes, avec des triplets iid extrêmes. Chacune des
quatre réponses ordonnées a masse 1/4 (énumération Python et identité de
moyenne blind dans Lean). Par produit, toute la suite observable a la loi
du nul. Cela vaut aussi comme contre-exemple pour un plafond supérieur.
La revue indépendante a vérifié la récurrence et souligné que cette
construction suppose une orientation fraîche. Elle ne s'applique pas en
général à une fonction fixe revisitée entre paires. Le diagnostic mesure
une réponse aux commandes. Sa valeur pour une tâche future reste à établir.

## Reproduction

Dans ce dossier, lancer `python3 check.py | diff -u exact.csv -`.
Calcul par coefficients binomiaux et convolution entière indépendante,
sans tirage ni approximation. Les 20 lignes comprennent aussi le seuil
binaire iid et son risque sous la loi extrême, puis le contre-exemple
à marges seules. Pour reproduire le reçu Lean depuis la racine, suivre
[les prérequis](../../evidence/lean-20261218/README.md) et copier le script
check.py de ce répertoire de vérification dans evidence/lean-ab13 avant
d'exécuter cette copie dans un arbre de travail séparé.
