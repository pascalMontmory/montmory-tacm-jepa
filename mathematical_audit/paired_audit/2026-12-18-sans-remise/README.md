# 18 décembre 2026 · Tirage adaptatif sans remise

## Veille primaire du jour

- [Junhan Sun](https://davidsunok.github.io/) et [profil GitHub](https://github.com/DavidSunok) relient ses travaux à SADL, INTACT et CLEAR-LeWM. [X](https://x.com/DavidSunok47) inaccessible par l’outil. Annonce attribuée au 13 décembre toujours non authentifiée ici. Aucun artefact identifié sur ces pages qui établisse une résolution générale. [Open Solved JEPA](https://github.com/vanwayplus/open_solved_jepa) se décrit comme indépendant.
- [SADL v1, 16 novembre 2026](https://arxiv.org/abs/2611.21596v1), [code gelé dc19e23, 16 décembre](https://github.com/zju3dv/SADL/tree/dc19e23622091251d84ce31cf69b6f8c9e5c493c). La pénalité vise le déficit de différences de l’encodeur. La distinction de normalisation des petits lots est déjà signalée au tableau 49 selon le registre initial. [INTACT v2, 3 décembre 2026](https://arxiv.org/abs/2607.26056v2) vise le contrôle sans recherche, avec [code distinct](https://github.com/zju3dv/INTACT-JEPA).
- [I-JEPA v3, 13 avril 2023](https://arxiv.org/abs/2301.08243v3) prédit des blocs masqués en représentation. [LeJEPA v3, 14 novembre 2025](https://arxiv.org/abs/2511.08544v3) ajoute une contrainte distributionnelle, [code gelé c293d29, 25 janvier 2026](https://github.com/galilai-group/lejepa/tree/c293d291ca87cd4fddee9d3fffe4e914c7272052).
- [Chen v1, 16 décembre 2026](https://arxiv.org/abs/2612.26987v1), [dépôt Lean 4](https://github.com/jsmy-CTH/why-jepa-can-fail). Dans deux objectifs spécifiés, le fond plus persistant peut être seul conservé à tous les minima globaux, avec précision annoncée de 1 % contre 99 % sur observation complète. C’est une antériorité pour la perte de contenu utile. Ici on borne le risque de manquer des échecs déjà définis, sans caractériser les minima. Recherche Lean complémentaire non concluante.

Les liens GitHub sans SHA désignent les pages consultées le 18 décembre, sans version épinglée. Aucun entraînement externe relancé, aucune recompilation des preuves de Chen. Seuls les contrôles ci-dessous ont été exécutés localement.

## Dénombrement et risque

Count.lean est autonome pour conserver Audit.lean intact. Safe construit les historiques de succès possibles par suppression, y compris ceux de poids nul. La politique peut dépendre de tout l’ordre. D est l’ensemble fixe des défauts, A la banque initiale, R le reste. counts conserve D inclus dans R et |R| + longueur = |A|. cutoff annule la somme des chemins au-delà de |A| − |D| succès, même pour des poids arbitraires.

Pour k ≤ |R| − |D|, product_bound majore la masse résiduelle par
∏ pour t de 0 à k−1 de (1 − |D| ε / (|R|−t)).
Policy exige sur les histoires Safe des poids positifs ou nuls, normalisés sur R non vide et minorés par ε/|R|. Le mélange uniforme usuel prend ε dans [0,1]. L’induction obtient la positivité du produit restant via un enfant sain disponible. Aucune hypothèse hors de Safe. La récursion somme uniquement sur R privé de D. Elle ne vérifie pas un générateur de tirages. Pour une simple borne B ≤ |D|, remplacer |D| par B augmente chaque facteur avant la coupure pour ε dans [0,1], puis le risque est nul. Cette dernière comparaison reste sur papier.

hostile.py prolonge le contrôle antérieur qui alternait les préférences. Il explore tous les sous-ensembles défectueux, horizons de 0 à N et N de 1 à 6. À chaque nœud, la composante libre du mélange peut choisir n’importe quelle paire. Une moyenne ne dépasse pas son maximum, donc les choix purs suffisent. Critère exact fixé avant calcul, maximum égal au produit tronqué, et contrôle hypergéométrique indépendant pour ε=1. Les 3 072 cas passent. Avec remise, deux tirages uniformes sur deux paires dont une défectueuse laissent 1/4 contre zéro. Aucun gain adaptatif garanti.

## Portée sémantique

semantics.py fixe cinq lois scalaires, deux fonds b et deux commandes a dans {−1,+1}. Déplacement réel du système jouet depuis zéro, axe +x, marge 1. La loi −a passe l’opposition stricte et échoue aux deux paires signées. La loi (2+b)a passe les deux paires signées mais varie avec le fond pour les deux commandes. Une marge directionnelle ne certifie donc pas l’invariance d’amplitude. Pour tester cette dernière, geler un bloc complet de quatre interventions comme unité avant de compter les défauts. Aucune conclusion sur un modèle appris.

## Rejeu depuis ce répertoire

Lean 4.8.0, mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac, Python 3.11.2. Les sorties brutes sont conservées.

```bash
set -eo pipefail
file="$PWD/Count.lean"
(cd "${MATHLIB_DIR:?Définir MATHLIB_DIR vers le projet mathlib compilé}" && lake env lean "$file") | diff -u lean.log -
for test in hostile semantics; do
  python3 "$test.py" | diff -u "$test.txt" -
done
```
