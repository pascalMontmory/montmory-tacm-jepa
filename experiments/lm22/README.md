# LM-22 · Faut-il diminuer la correction du gradient au cours de l'entraînement ?

**La correction adaptative dépasse le témoin dense dans 13 paires sur 16,
mais ne gagne que 8 fois sur 16 face à la correction fixe.** Son avantage
moyen sur le fixe est inférieur à 0,001 nat par octet dans chaque série.
L'extinction progressive dégrade légèrement la moyenne face au fixe.
Aucune des trois nouvelles variantes ne passe le critère dans les deux séries.

![Gains et coefficients au fil des 1 024 mises à jour](curves.svg)

## Résultats à 1 024 pas

80 entraînements au total, deux séries de huit initialisations et cinq
méthodes. Pour chaque série, la perte réservée du témoin dense est de
2,29005 puis 2,27178 nats par octet. Les gains sont calculés en soustrayant
la perte de la variante à celle du témoin. Les colonnes doubles donnent
la série 1 puis la série 2. Les erreurs d'arrondi portent sur les dernières décimales.

| Méthode | Gain série 1 | Gain série 2 | Victoires sur 8 face au dense | Surcoût médian face au dense |
|---|---:|---:|---:|---:|
| Fixe | +0,01939 | +0,01535 | 6 puis 7 | 5,12 % puis 3,62 % |
| Extinction | +0,01685 | +0,01356 | 6 puis 6 | 2,55 % puis 1,52 % |
| Adaptatif | +0,01961 | +0,01635 | 6 puis 7 | 7,42 % puis 7,07 % |
| Combiné | +0,01667 | +0,01400 | 6 puis 6 | 2,85 % puis 6,97 % |

Le protocole exigeait dans chaque série un gain ≥ 0,01 face au dense,
au moins 7 victoires sur 8, une moyenne meilleure que le fixe et un
surcoût médian ≤ 10 %. L'adaptatif passe dans la deuxième série et échoue
sur le nombre de victoires dans la première. Un contrôle complémentaire
compte 5 puis 3 victoires de l'adaptatif face au fixe. Le coefficient
adaptatif moyen sur les 64 derniers pas reste à 0,815 puis 0,831.

Le fixe conserve ici une partie du gain à 1 024 pas. Sur le troisième
passage de [LM-21](../lm21/) il avait perdu 0,00112 nat par octet à cet
horizon. La persistance varie donc selon les séries. Les textes et les
graines changent ensemble. Les temps incluent la préparation et excluent
la validation. Les processus partagent le CPU avec d'autres calculs.
Les résultats à nombre de pas égal ne démontrent pas un gain à temps égal.

## Méthodes comparées

[Protocole avant entraînement](protocol.md) · [Code](run.py) · [Mesures](results/).
Le petit Transformer à poids partagés de [LM-21](../lm21/) apprend à prédire
le prochain octet, sans biais de sortie. Chaque série comprend huit paires
par comparaison sur les quatre livres de LM-08. Chaque graine sert aux
cinq méthodes avec les mêmes poids initiaux et les mêmes lots. Les passages
des deux séries sont disjoints et distincts de LM-21.

Soient G le gradient brut de la matrice partagée et Z la correction de
LM-21. Cette dernière est le produit extérieur de la fréquence des cibles
du lot centrée sur la population d'entraînement et de la moyenne mobile
des états cachés des lots précédents. On utilise G + bZ avant AdamW.

| Variante | Coefficient b |
|---|---|
| Dense | 0 |
| Fixe | 1 |
| Extinction | 1 jusqu'au pas 256, puis diminution linéaire jusqu'à 0 au pas 768 |
| Adaptatif | 1 pendant 64 pas, puis rapport C/V limité à [0,1], nul si V ≤ 0 |
| Combiné | Produit du coefficient adaptatif et du coefficient d'extinction |

C et V sont les moyennes mobiles de −⟨G,Z⟩ et de la norme carrée de Z.
Le nouveau lot pèse 5 %. Comme Z est centré conditionnellement au passé,
le premier produit estime l'opposé de la covariance sommée sur les entrées.
Le choix de b précède l'observation du lot. Les états du contrôle sont
mis à jour à partir du gradient brut. Les méthodes avec extinction cessent
le calcul du contrôle au pas 768.

## Ce que démontre Lean

[Schedule.lean](Schedule.lean) · [Compilation des dépendances et des cinq preuves](lean.log).

- `lagged_mean` réutilise LM-21 pour prouver le centrage en présence
  de deux multiplicateurs dépendant de l'historique.
- `clip_bounds` borne le poids adaptatif entre zéro et un.
- `taper_safe` et `clipped_safe` utilisent le théorème
  `PRNG.CertifiedControl.robust_quadratic_bound`. Si l'estimation de C
  est une borne inférieure du vrai moment et celle de V une borne supérieure
  positive, la correction limitée puis atténuée ne peut augmenter la
  trace de covariance. La variation de trace s'écrit −2bC + b²V pour
  les moments vrais.
- `stale_example` montre pourquoi ces hypothèses importent. Avec C réel
  nul et V réel égal à un, des estimations valant toutes deux un donnent
  b = 1 et une augmentation de variance de un.

Les moyennes mobiles empiriques n'apportent pas ces bornes à chaque pas.
Les preuves concernent le gradient avant AdamW. Elles ne prédisent ni la
perte finale ni la vitesse de convergence.

## Transfert à poids fixes sur SmolLM2-135M

[Plan complémentaire](transfer.md) · [Calcul des gradients](transfer.py) ·
[Résultats](results/transfer.csv). À partir des moments de chaque population
de LM-21, on calcule un coefficient puis on le fige pour 16 nouvelles
fenêtres de 64 cibles, quatre par livre. La matrice liée de 49 152 × 576
reçoit les contributions de l'entrée et de la sortie. La baisse de trace
de covariance est calculée par rapport au gradient dense de la nouvelle
population, via l'identité quadratique de LM-21.

| Positions pilote → test | Poids transféré | Baisse avec b = 1 | Baisse avec transfert |
|---|---:|---:|---:|
| 8 192 → 12 288 | 0,6425 | 15,99 % | 21,42 % |
| 16 384 → 20 480 | 0,6821 | 10,24 % | 18,56 % |

La correction de fréquence est centrée sur chaque population de test
et la moyenne des états provient de fenêtres en amont. L'écart maximal
de moyenne par coordonnée est inférieur à 10⁻⁷. Cette expérience vérifie
un transfert entre passages à checkpoint fixe. Elle ne teste pas le
lissage pendant un entraînement de SmolLM2.

## Reproduire

PyTorch CPU 2.7.1, dépendances et checkpoint LM-07, livres vérifiés de
LM-08, Lean 4.8.0 et Mathlib construite dans la bibliothèque sœur.
Le deuxième argument du rejeu doit désigner un dossier neuf.
Les contrôles des CSV reprennent aussi les deux populations de LM-21.

```bash
python check.py results
python plot.py results --check
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm08-books /tmp/lm22-new /tmp/lm07-model
```
