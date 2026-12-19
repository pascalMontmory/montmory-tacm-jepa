# LM-12 · Les corrélations entre canaux rendent-elles le filtrage rentable ?

L'analyse en composantes principales (ACP) resserre la borne de [LM-11](../lm11/).
Avec 48 composantes et 1 % de masse d'attention autorisée, on peut écarter
**15,90 % des scores visibles**. Le calcul du filtre dépasse l'économie.
Aucune variante n'atteint le seuil fixé dans le [protocole](protocol.md).

![Scores écartés pour chaque rang](scores.svg)

## Du produit scalaire à la borne Lean

Sur les 352 clés candidates après RoPE, on soustrait la moyenne et on
détermine les axes principaux de chaque groupe de clés par décomposition
en valeurs singulières. Ces clés précèdent toutes les requêtes examinées.
Le témoin utilise les premiers axes d'origine avec le même centrage.
On note B le produit de la requête avec la moyenne plus le produit sur
les r axes conservés. Les vecteurs u et v décrivent les coordonnées restantes.

$$
s=\frac{B+u^\top v}{8}\leq\frac{B+\lVert u\rVert_2\lVert v\rVert_2}{8}.
$$

[Residual.lean](Residual.lean) vérifie trois étapes en nombres réels.
La décomposition du score et le mélange des lois sont des hypothèses.
La preuve ne certifie ni la décomposition numérique ni les arrondis.

```mermaid
flowchart TD
    C["Cauchy-Schwarz · Mathlib"] --> S["score_bound · un score"]
    S --> R["removed_le · somme des poids retirés"]
    R --> T["residual_screen · erreur par coordonnée"]
    P["PRNG · variation totale"] --> D["LM-10 · drop_bound"]
    D --> G["LM-11 · screen"]
    G --> T
```

[measure.py](measure.py) calcule les normes résiduelles par différence
des carrés des normes. Il additionne les exponentielles des majorants
par blocs de 16 puis applique la règle des ancres de LM-11. Les décisions
précèdent le calcul dense de contrôle. Les quatre extraits de LM-08
comptent chacun 512 tokens, 9 têtes et 128 requêtes dans le bloc 30
de SmolLM2-135M. Les scores et les contrôles sont en float64 après
projection du modèle en float32.

## Bilan à 1 % de masse

Les retraits et les économies sont rapportés à l'ensemble des scores
causalement visibles des requêtes étudiées. Une économie négative signifie
des multiplications supplémentaires pour les scores.

| Rang ACP | Retrait brut | Économie sans préparation | Économie avec projections |
|---:|---:|---:|---:|
| 8 | 0,00 % | −11,04 % | −14,68 % |
| 16 | 0,02 % | −20,82 % | −27,89 % |
| 32 | 2,21 % | −38,26 % | −52,16 % |
| 48 | 15,90 % | −44,19 % | −64,93 % |

Au rang 48, le retrait varie de 10,02 % à 21,48 % selon l'extrait.
L'erreur relative L2 maximale sur les 36 couples tête-extrait atteint
1,09 %. La garantie absolue par coordonnée dépend de l'amplitude des
valeurs. Tous les contrôles passent à 10⁻¹⁰ près. À 5 % de masse, l'ACP
de rang 48 retire 32,71 % des scores avec une erreur relative maximale
de 5,37 % et un surcoût estimé de 48,12 %.

### Coûts et limite de la méthode

Par extrait, le témoin dense demande 64 multiplications par score visible.
Le filtre demande r+1 multiplications par paire candidate, puis recalcule
les scores conservés en entier. La préparation comptée ajoute un produit
avec la moyenne par requête et les projections de 9 × 128 requêtes et
3 × 352 clés sur r axes pour l'ACP. La décomposition, les normes, les
exponentielles, le tri, la mémoire et le passage arrière restent exclus.

**Analyse supplémentaire.** Même avec préparation gratuite et réutilisation
parfaite des produits partiels, chaque score écarté économise seulement
64−r multiplications, et chaque candidat coûte un produit de normes.
Au rang 48, il reste 16 dimensions à éviter. Le gain moyen théorique
tombe à 2,75 % à 1 % de masse et 6,95 % à 5 %. Ces chiffres portent
uniquement sur les produits des scores. Aucun temps d'entraînement
n'a été mesuré. Une prochaine piste serait de partager une seule décision
entre plusieurs requêtes.

## Reproduction depuis ce dossier

[Résultats détaillés](results.csv) · [Compilation Lean](lean.log).
Reprendre Lean 4.8.0, la bibliothèque sœur avec Mathlib construite,
les poids et dépendances de LM-07 et les fichiers de LM-08.
Utiliser un chemin de sortie neuf pour le rejeu.

```bash
python check.py results.csv
python plot.py --check
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm07-model /tmp/lm08-books /tmp/lm12-new.csv
```
