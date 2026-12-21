# MT-07 · Prédiction du prochain octet sous un plafond de huit secondes CPU

**21 décembre 2026.** Sur les quatre ouvrages, le petit Transformer
prédit mieux que le modèle spectral de MT-06. Le spectral devance la
variante JEPA sur chaque livre. Le critère de supériorité face aux deux
réseaux échoue. Le 5-gramme de MT-06 reste le meilleur repère en précision.

[Plan avant mesure](protocol.md) · [Code](bench.py) · [Mesures par graine](results/)
· [Contrôles](test_model.py) · [Vérification des agrégats](check.py)

## Résultats en bits par octet

Une valeur basse indique une meilleure prédiction. Chaque réseau a trois
initialisations par ouvrage. Le spectral est déterministe. Le total est
pondéré par les 341 054 octets de test. Chaque modèle est propre à un
ouvrage. Les livres, les découpes et les passages de test sont ceux de
[MT-06](../mt06/). Les résultats ne constituent donc pas une validation
sur de nouveaux livres.

| Ouvrage | Octets | Transformer | Spectral | JEPA avec lecture linéaire |
|---|---:|---:|---:|---:|
| [Pride and Prejudice](results/1342.csv) | 73 795 | 2,601 | 2,714 | 3,004 |
| [Discours de la méthode](results/13846.csv) | 69 831 | 2,476 | 2,646 | 3,003 |
| [Les trois mousquetaires](results/13951.csv) | 139 847 | 2,552 | 2,662 | 2,918 |
| [The Adventures of Sherlock Holmes](results/1661.csv) | 57 581 | 2,756 | 2,796 | 3,061 |
| **Ensemble** | **341 054** | **2,581** | **2,693** | **2,978** |

Les trois graines confirment cet ordre pour chaque livre. Par rapport
au spectral, le Transformer économise 0,111 bit par octet en moyenne.
À titre de repères, le trigramme et le 5-gramme de MT-06 obtiennent
respectivement 2,630 et 1,896. Leur temps CPU n'est pas mesuré ici.

## Budget et portée

| Méthode | Coefficients ajustés | Pas par apprentissage | CPU médian pour apprendre | CPU médian pour évaluer un livre |
|---|---:|---:|---:|---:|
| Spectral | 1 065 280 | 1 factorisation | 0,075 s | 0,788 s |
| Transformer | 45 424 | 904 à 1 004 | 7,995 s | 0,279 s |
| JEPA avec lecture | 54 784 | 726 à 782 | 7,995 s | 0,310 s |

Le budget est un plafond par apprentissage sur un fil. Le spectral
s'arrête après la factorisation. Le temps de sélection du rang et du
contexte pendant MT-06 est exclu. Les réseaux consomment presque tout
le budget. À la fin du délai, le dernier pas qui dépasse le plafond est
annulé. Le temps enregistré s'arrête au dernier pas conservé. Le coût
des évaluations inclut la production des pertes. Les tailles des livres
diffèrent. Ces durées dépendent des implémentations et du processeur.

Les coefficients spectraux comprennent les tableaux denses et les
256 probabilités de l’unigramme. Les totaux neuronaux comptent les
paramètres entraînables. La copie mobile du JEPA et les états de
l’optimiseur en sont exclus. Les tailles, les contextes et les quantités
d’exemples effectivement traités diffèrent.

Le Transformer apprend directement les probabilités des octets. La
variante JEPA apprend à prédire la représentation d’un octet futur isolé.
Une couche linéaire apprend simultanément à lire le prochain octet dans
les états de contexte, sans transmettre son gradient à l’encodeur. Les
tests contrôlent cette séparation, la mise à jour de la cible, la causalité
et l’alignement des blocs de test. Les réseaux voient 17 à 32 octets de
contexte au test, le spectral en voit deux. Cette comparaison porte sur
cette lecture et ce petit modèle. Elle ne classe pas les architectures
JEPA en général.

## Vérification et rejeu

Depuis ce dossier, le calcul des moyennes utilise uniquement Python 3.

```bash
python3 check.py results
```

Pour refaire les apprentissages, utiliser NumPy 2.2.6 et PyTorch 2.7.1
CPU. Le script lance quatre processus, un par livre, sur un fil chacun.
Le téléchargement est facultatif si les fichiers vérifiés sont disponibles.

```bash
(cd ../mt06 && bash fetch.sh /tmp/mt07-books)
bash replay.sh /tmp/mt07-books
```

Le rejeu utilise les nombres de pas enregistrés pour comparer les sommes
de pertes à l'identique. La reproductibilité numérique dépend du matériel
et des bibliothèques. Pour mesurer à nouveau le plafond CPU, utiliser un
dossier neuf et omettre l’argument de rejeu.

```bash
bash campaign.sh /tmp/mt07-books /tmp/mt07-timed
python3 check.py /tmp/mt07-timed
```

Le rejeu local à nombre de pas fixé a reproduit exactement les sommes
de pertes des 28 mesures. Les durées changent lors du rejeu.
