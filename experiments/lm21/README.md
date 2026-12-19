# LM-21 · Réduire la variance du gradient d'une matrice de sortie sans biais

**Le gain d'apprentissage observé au début s'estompe.** Sur le petit
Transformer à poids partagés, les 24 paires favorisent la correction au
pas 256. Dans l'essai prolongé, seules quatre des huit paires la favorisent
au pas 1 024. Sur SmolLM2-135M à poids fixes, la correction réduit la
variance du gradient de la matrice partagée de 16,20 % puis 19,02 %.
Aucun entraînement de SmolLM2 n'est effectué ici.

![Gain de perte réservée au cours des 1 024 mises à jour](horizon.svg)

## Du biais de LM-16 à une matrice

[LM-16](../lm16-20/) utilisait le biais de sortie, absent de SmolLM2.
Pour la matrice W de taille vocabulaire × largeur, on ajoute au gradient
G une matrice de rang au plus un. Le vecteur f contient les fréquences des
cibles du lot et F les fréquences exactes de la population d'entraînement.
Le vecteur m est fixé avant le tirage.

$$
G' = G+Z,\qquad Z=(f-F)m^\top.
$$

Dans les petits modèles, m est nul au premier pas, puis prend la moyenne
des états cachés du premier lot. Les lots suivants actualisent cette moyenne
avec un coefficient de 0,1. Quand W est partagée avec les embeddings, la
correction est appliquée une seule fois après la rétropropagation complète.
Les textes réservés n'interviennent ni dans F ni dans m.

### Garanties vérifiées en Lean

[Matrix.lean](Matrix.lean) · [Journal de compilation](lean.log) ·
[Bibliothèque PRNG](https://github.com/pascalMontmory/lean-verified-research/tree/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG).

- `entry_mean` applique `CertifiedControl.preserves_mean` à chaque entrée.
- `history_mean` applique `PredictableControl.predictable_preserves_mean`
  lorsque m dépend de l'historique et F est l'espérance conditionnelle de f.
- `trace_delta` somme le développement quadratique sur les coordonnées.
- `gain_condition` précise quand la trace de covariance diminue.

Pour une correction centrée, la variation de cette trace est

$$
2\,\mathbb E\langle G-\mathbb E G,Z\rangle_F+\mathbb E\Vert Z\Vert_F^2.
$$

Il faut donc une covariance suffisamment négative. Ces égalités en nombres
réels concernent les gradients avant AdamW. Elles ne garantissent pas la
moyenne des mises à jour adaptatives, la convergence ni la fidélité des
calculs en virgule flottante.

## Essai principal et réplication

[Protocole avant mesure](protocol.md) · [Code](paired.py) · [CSV](results/).
64 entraînements, huit graines par série et deux variantes par architecture.
Le petit Transformer de LM-01 conserve un bloc de largeur 48, 4 têtes et
256 octets possibles. On retire le biais de sortie. L'architecture liée
partage les embeddings initialisés avec écart type 0,02. L'autre conserve
l'initialisation de LM-01. Les comparaisons portent sur des paires au sein
d'une architecture, avec les mêmes poids initiaux et les mêmes lots.

Quatre livres de LM-08, fenêtres et validation de LM-16. Chaque série
utilise 2 048 fenêtres d'entraînement et 256 fenêtres réservées de 64 cibles.
Les graines 301 à 308 utilisent le milieu des fichiers, puis 401 à 408
des passages décalés de −65 536 octets. AdamW à 0,003, lots de huit,
tirage uniforme avec remise. Le gain est la perte réservée du témoin moins
celle de la variante en nats par octet. Une valeur positive favorise LM-21.

| Poids et série | Perte témoin | Gain à 256 pas | Victoires | Baisse de variance de projection | Surcoût médian |
|---|---:|---:|---:|---:|---:|
| Indépendants 1 | 2,45357 | 0,00750 | 8/8 | 39,59 % | 1,78 % |
| Indépendants 2 | 2,42591 | 0,00747 | 8/8 | 38,75 % | 4,73 % |
| Partagés 1 | 2,55984 | 0,02759 | 8/8 | 42,88 % | 1,75 % |
| Partagés 2 | 2,54930 | 0,03560 | 8/8 | 42,78 % | 4,60 % |

Seuls les poids partagés passent les quatre critères dans les deux séries.
Les poids indépendants restent sous le gain minimal de 0,01. La variance
est mesurée aux poids finaux corrigés sur les 2 048 fenêtres, avant et après
correction de la seule contribution de projection. Le chemin des embeddings
est exclu de ce diagnostic local. Les temps incluent la préparation spécifique,
hors validation et diagnostic, CPU partagé, quatre processus concurrents.
Ils ne permettent pas de conclure à un gain à temps égal.

## Persistance sur une troisième série

[Plan complémentaire](horizon.md) fixé après les essais principaux.
16 entraînements supplémentaires sur des fenêtres décalées de +65 536
octets, huit paires à poids partagés, mêmes livres, nouvelles graines.

| Pas | Perte témoin | Gain | Victoires |
|---:|---:|---:|---:|
| 256 | 2,53600 | +0,02918 | 8/8 |
| 512 | 2,39284 | +0,01339 | 8/8 |
| 768 | 2,28694 | +0,00023 | 5/8 |
| 1 024 | 2,20858 | −0,00112 | 4/8 |

Le critère de persistance échoue. Le surcoût médian atteint 5,09 % à
1 024 pas. Les graines partagent des corpus. Le test ne distingue pas
l'effet du nombre de passages sur les données de celui du nombre de pas.

## Diagnostic SmolLM2-135M

[Autograd sur les poids partagés](large.py) · [Mesures](results/large.csv).
La matrice 49 152 × 576 reçoit cette fois les deux contributions, entrée
et sortie. Deux populations de 16 fenêtres de 64 cibles, quatre par livre,
commencent aux positions 8 192 et 16 384 des segments tokenisés LM-08.
On estime m sur une fenêtre distincte par livre, 512 tokens en amont.
F est la moyenne des fréquences dans chaque population. Les gradients
sont calculés au checkpoint de LM-07, sans mise à jour.

| Population | Trace dense | Trace corrigée | Réduction |
|---|---:|---:|---:|
| 1 | 27,74568 | 23,25038 | 16,20 % |
| 2 | 26,74032 | 21,65440 | 19,02 % |

L'écart maximal de moyenne par coordonnée dû à la correction est inférieur
à 6 × 10⁻⁹. Le coefficient utilisé est 1. Le [contrôle](check.py) calcule
aussi a posteriori le coefficient quadratique optimal sur chaque population,
sans l'utiliser pour produire ces résultats. Les deux populations sont
petites. La mesure porte uniquement sur la matrice liée.

## Reproduction depuis ce dossier

PyTorch CPU 2.7.1, dépendances et checkpoint LM-07, fichiers vérifiés de
LM-08, Lean 4.8.0 et Mathlib de la bibliothèque sœur. Choisir un dossier
de sortie neuf. Les contrôles des CSV ne nécessitent aucun téléchargement.

```bash
python check.py results
python plot.py results --check
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm08-books /tmp/lm07-model /tmp/lm21-new
```
