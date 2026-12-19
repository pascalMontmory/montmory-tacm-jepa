# LM-11 · Peut-on écarter des clés avant de calculer leurs scores ?

**Résultat négatif pour la règle testée.** Sur les quatre extraits du
[protocole](protocol.md), les extrêmes des clés ne permettent d'écarter
aucun bloc. Le calcul dense révèle pourtant que 39,93 % des scores visibles
correspondent à des blocs qu'on pourrait retirer sous 1 % de masse cumulée.
Ce chiffre concerne 128 requêtes du dernier bloc, avec des blocs de 16 clés.

## De la bibliothèque à la décision

[Recherche lexicale](Candidates.md) dans huit modules PRNG de
[lean-verified-research](https://github.com/pascalMontmory/lean-verified-research/tree/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG).
Les 25 correspondances sur 62 énoncés servent à repérer des candidats.
Le transfert retenu combine `expectation_bounds` avec la borne de variation
totale déjà utilisée dans [LM-10](../lm10/). [Quatre théorèmes Lean](Screen.lean)
et leur [journal de compilation](lean.log) précisent les hypothèses.

```mermaid
flowchart TD
    Q["score_le · extrêmes par coordonnée"] --> B["block_le · exponentielles"]
    B -. "somme des blocs retenus pour suppression" .-> U["D ≤ U"]
    U --> M["mass_le · masse supprimée ≤ ε"]
    M --> S["screen · erreur absolue ≤ ε × amplitude"]
    P["PRNG · expectation_tv_bound"] --> V["LM-10 · value_stability"]
    V --> D["LM-10 · drop_bound"]
    D --> S
    E["PRNG · expectation_bounds"] --> S
    style S fill:#bcead9,color:#12352c
```

Pour chaque coordonnée, on utilise la clé maximale si la requête est
positive et la minimale sinon. Le vecteur ainsi formé peut combiner les
extrêmes de clés différentes. Cela donne une borne sûre en nombres réels,
potentiellement très large. Pour un bloc de taille n, son poids avant
normalisation est majoré par n fois l'exponentielle du score majorant.

On conserve la position 0 et les positions 353 à t. Leur poids Z est
connu. On trie les autres blocs par majorant croissant et on cumule leurs
majorants dans U tant que le critère suivant reste vérifié.

$$
(1-\varepsilon)U\le\varepsilon Z
\quad\Longrightarrow\quad
\frac{D}{D+R}\le\varepsilon
\quad\Longrightarrow\quad
|A_i-\widehat A_i|\le\varepsilon(b_i-a_i).
$$

D désigne le poids supprimé, R le poids conservé. La preuve suppose
D ≤ U, R ≥ Z > 0, un mélange des lois conservée et retirée, et des valeurs
fixées dans chaque intervalle. Le trait pointillé indique le passage de
la borne par bloc à la somme, laissé comme hypothèse dans `mass_le`.
Les tests numériques portent sur des projections float32 puis des scores
float64. Lean ne certifie ni les arrondis ni l'implémentation Python.

## Où se perd la possibilité de calculer moins ?

SmolLM2-135M gelé, quatre séquences de 512 tokens issues de [LM-08](../lm08/),
neuf têtes, positions 384 à 511. Les pourcentages utilisent comme dénominateur
les 2 066 688 couples requête-clé visibles, têtes et extraits réunis.

| Taille | Budget | Extrêmes avant scores | Poids exacts des blocs et Z | Poids et normalisateur exacts |
|---:|---:|---:|---:|---:|
| 16 | 1 % | 0 % | 38,39 % | 39,93 % |
| 32 | 1 % | 0 % | 34,30 % | 35,46 % |
| 16 | 5 % | 0 % | 58,37 % | 60,90 % |
| 32 | 5 % | 0 % | 55,30 % | 57,63 % |

Les deux dernières colonnes exigent les scores denses. Pour des blocs
de 16 à 1 %, le normalisateur partiel coûte seulement 1,54 point.
L'essentiel de l'écart vient du majorant par extrêmes. Son calcul ajoute
l'équivalent de 9,81 % de produits scalaires pour 16 clés ou 4,91 % pour
32, avant même le tri. Le seuil préalable de 10 % d'économie nette
échoue. Aucun gain de temps ni d'entraînement n'est revendiqué.

### Contrôle ajouté après la mesure

Comme la règle initiale ne retire rien, [control.py](control.py) applique
la suppression fondée sur les scores complets à 1 % par blocs de 16.
Il recalcule le softmax masqué et vérifie les 294 912 inégalités par
coordonnée à 10⁻¹⁰ près. Sur les 36 couples tête-extrait, l'erreur relative
L2 sur les 128 sorties de chaque tête va de **0,46 % à 5,33 %**, médiane
**0,87 %**. Une petite erreur absolue peut représenter une fraction importante
d'une sortie proche de zéro. Les gradients et la qualité du texte restent
à mesurer pour toute méthode de suppression effective.

[Mesures principales](results.csv) · [Contrôle dense](control.csv)

## Reproduction depuis ce dossier

Reprendre Lean 4.8.0, Mathlib construite dans la bibliothèque sœur,
les dépendances et poids de LM-07 et les quatre fichiers vérifiés de LM-08.
Les deux sorties du rejeu doivent être nouvelles.

```bash
python check.py results.csv control.csv
python scan.py ../../../lean-verified-research/lean | diff - Candidates.md
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm07-model /tmp/lm08-books /tmp/lm11-main.csv /tmp/lm11-control.csv
```
