# LM-23 · La correction améliore-t-elle la perte à temps CPU égal ?

**À quatre secondes CPU, aucune variante ne passe les critères sur les
deux séries.** Chacune gagne 10 comparaisons sur 16 face au témoin dense.
Le gain moyen est positif pour les deux variantes dans chaque série.
La dispersion entre les graines limite la portée du résultat.

![Gains de perte par paire](pairs.svg)

## Comparaisons au budget principal de quatre secondes

Le gain est la perte du témoin dense moins celle de la variante en nats
par octet sur le texte réservé. Les pas sont des moyennes sur huit graines.

| Série | Variante | Pas | Gain | Victoires |
|---|---|---:|---:|---:|
| 1 | Dense | 670,1 | — | — |
| 1 | Fixe | 667,5 | +0,01924 | 6/8 |
| 1 | Adaptatif | 656,3 | +0,01249 | 5/8 |
| 2 | Dense | 718,5 | — | — |
| 2 | Fixe | 689,8 | +0,00688 | 4/8 |
| 2 | Adaptatif | 688,8 | +0,01145 | 5/8 |

Les pertes denses sont 2,38312 et 2,40347. À deux secondes CPU, mesure
secondaire, le fixe gagne 0,02035 et 0,01927 avec 7 victoires sur 8
dans chaque série. L'adaptatif gagne 0,01483 et 0,01868, avec 7 puis
6 victoires. Le critère principal reste celui des quatre secondes.
Il faut gagner au moins 0,01 nat par octet et au moins 7 paires sur 8
dans chacune des séries. Pour privilégier l'adaptatif, il doit aussi battre
le fixe en moyenne dans les deux séries.

## Comment le budget est compté

[Protocole](protocol.md) · [Code](cpu.py) · [CSV retenus](results/) ·
[Contrôle indépendant](check.py). Le petit Transformer lié de LM-22
reçoit les mêmes lots dans le même ordre pour les pas communs de chaque
paire. Le nombre de pas varie selon le temps consommé. Les cinq éléments
communs sont le modèle, l'initialisation, les textes, AdamW et la validation.
Les séries changent les graines et les passages des quatre livres.

Le compteur de temps CPU du processus inclut la préparation spécifique,
les tirages et les mises à jour. Il est suspendu pour la validation.
Chaque entraînement utilise un thread, avec quatre processus concurrents.
Le dernier pas commencé est terminé. Le dépassement maximal à quatre
secondes atteint 0,169 %, sous la limite de 1 %. Les temps muraux médians
à cette échéance vont de 4,008 à 4,017 secondes. L'activité concurrente
sur la machine, dont LM-24 et les compilations Lean, peut modifier le
nombre d'opérations réalisées par seconde CPU.

[Incident de chronométrage](clock.md). Le premier passage de 48 entraînements
a été écarté et [archivé](initial/) après une lecture tardive de
2,164 microsecondes. Les 48 entraînements de décision ont été rejoués.

[Clock.lean](Clock.lean) vérifie que le dépassement est inférieur à la durée
du dernier intervalle si celui-ci commence sous le budget. Il borne
l'écart des durées de deux essais et décompose l'écart de perte en gain
à pas égal et effet du nombre de pas. Les horodatages sont vérifiés en
Python. Lean ne certifie pas l'horloge ni le gain expérimental.
[Journal de compilation](lean.log).

## Reproduction depuis ce dossier

PyTorch CPU 2.7.1, livres vérifiés de LM-08 et Lean 4.8.0 avec Mathlib
construite dans la bibliothèque sœur. Les pas et les pertes d'un rejeu
dépendent de la machine. Choisir un dossier neuf.

```bash
python check.py results
python plot.py results --check
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm08-books /tmp/lm23-new
```
