# LM-13 · Quelles têtes peuvent partager le calcul des valeurs ?

Sur SmolLM2-135M, partager le préfixe entre toutes les requêtes voisines
dégrade fortement les sorties. Un test exploratoire limité aux têtes 3 et 4
conserve une erreur relative inférieure à 1 % sur chacun de quatre passages
supplémentaires. Il économise **5,45 % des produits QK et AV** des requêtes
étudiées. Le seuil de 10 % du [protocole](protocol.md) reste hors de portée.
Aucune accélération du modèle ou de son entraînement n'a été mesurée.

![Erreurs par tête pour deux requêtes consécutives](heads.svg)

## Test principal

Même bloc 30, mêmes quatre séquences LM-11 de 512 tokens, mêmes 128 requêtes
finales. Pour chaque tête, les positions 0 et 353 à t sont traitées séparément.
Pour les 352 autres clés, on réutilise la somme des poids avant normalisation
et la somme pondérée des valeurs de la première requête du groupe. Seule
cette première requête calcule les deux produits complets sur ce préfixe.
Les groupes sont consécutifs et le représentant n'utilise aucun token futur.

| Groupe | Produits évités | Erreur du partage causal | Première requête à masse exacte | Minimum à masse exacte |
|---:|---:|---:|---:|---:|
| 2 | 39,24 % | 17,40 % | 9,06 % | 5,50 % |
| 4 | 58,86 % | 24,43 % | 12,54 % | 7,71 % |
| 8 | 68,67 % | 24,73 % | 13,92 % | 9,04 % |

Erreurs L2 sur les sorties avant projection, rapportées à la norme dense
des quatre extraits réunis. Les produits évités concernent la troisième
colonne. Les deux dernières isolent le coût en précision du partage des
valeurs quand chaque requête conserve sa masse exacte sur le préfixe.
[Mesures](results.csv) et [code](measure.py). Les projections sont en
float32 puis les calculs en float64. Le groupe de taille 1 reproduit le calcul dense.

## Ce que démontre Lean

On décompose la sortie d'une tête en moyenne du préfixe f de masse a et
moyenne des autres positions h de masse 1−a. Si le partage remplace f par c
et a par d, l'erreur par coordonnée s'écrit

$$
(af+(1-a)h)-(dc+(1-d)h)=a(f-c)+(a-d)(c-h).
$$

À masse exacte, l'erreur quadratique vaut donc a²(f−c)².
Le représentant optimal par groupe est la moyenne des f pondérée par a².
On applique [ConditionalAveraging](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/ConditionalAveraging.lean)
en pondérant les groupes par leur somme de a² et les requêtes dans chaque
groupe par a², après normalisation. La variance interne fixe le minimum
d'erreur pour un unique représentant par groupe à masse exacte.

```mermaid
flowchart TD
    A["fixed_mass · poids au carré"] -. "choix des lois" .-> B["shared_error · variance et écart à la moyenne"]
    P["PRNG · expectation_joint et mse_bias_variance"] --> B
    C["ConditionalAveraging · integrate et removedVariance"] --> B
    B --> D["shared_minimum · meilleur représentant"]
    E["changed_mass · masse modifiée"] --> F["Terme supplémentaire dépendant des autres positions"]
```

[Quatre preuves Lean](Shared.lean) · [Journal](lean.log). Le minimum théorique
peut utiliser des requêtes futures. Il sert à diagnostiquer la limite à masse
fixe. Il ne borne pas le partage qui modifie aussi la masse. Le code teste la
décomposition sur chaque groupe et coordonnée, tolérances absolue et relative
de 10⁻¹⁰. Les preuves sur les réels ne certifient pas les arrondis.

## Test exploratoire sur des passages distincts

[Recherche par tête](selective.py) après la première mesure. On conserve
tous les scores QK et la masse exacte. Seul le produit des poids du préfixe
par les valeurs (AV) est partagé. Les tailles 1, 2, 4 et 8 sont évaluées
par tête, sous les seuils de 1 % par extrait et 5 % par tête et extrait.
La configuration retenue groupe les requêtes par deux pour la tête 3,
par quatre pour la tête 4, et laisse les sept autres intactes (indices depuis zéro).

[Choix figé](followup.md) avant de tester les tokens 512 à 1023 de chaque
segment. Les fenêtres sont disjointes et proviennent des mêmes livres.
[Rejeu du calcul sélectif](adjacent.py) · [Résultats](adjacent.csv).

| Livre LM-08 | Erreur initiale | Erreur adjacente | Pire tête adjacente |
|---|---:|---:|---:|
| 1342 | 0,56 % | 0,63 % | 1,31 % |
| 1661 | 0,95 % | 0,98 % | 1,96 % |
| 13951 | 0,94 % | 0,74 % | 2,15 % |
| 13846 | 0,73 % | 0,88 % | 2,14 % |

Sur 9 têtes, on évite 352 × (64 + 96) produits de dimension 64 sur
2 × 9 × 57 408 produits visibles. Ce compte exclut les normalisations,
les copies et la gestion des groupes. Il ne prédit pas le temps réel.
La perte de prédiction et les gradients restent à contrôler.

## Reproduction depuis ce dossier

Reprendre les dépendances et poids de LM-07, les quatre fichiers LM-08,
Lean 4.8.0 et Mathlib construite dans la bibliothèque sœur. Choisir deux
sorties neuves pour le rejeu.

```bash
python selective.py results.csv adjacent.csv --check
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm07-model /tmp/lm08-books /tmp/lm13-first.csv /tmp/lm13-next.csv
```
