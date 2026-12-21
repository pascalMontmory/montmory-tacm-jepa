# MT-06 · Prédire le prochain octet dans quatre livres

**21 décembre 2026.** Le modèle spectral sans gradient bat l’unigramme
et le bigramme sur les quatre fins de livres. Le modèle interpolé perd
face au trigramme dans les quatre cas. Le critère de faisabilité est
atteint, le critère comparatif échoue.

[Protocole](protocol.md) · [Calcul](measure.py) · [Validation](results/validation.csv)
· [Test](results/test.csv) · [Pertes par bloc](results/blocks.csv)
· [Contrôle de lissage](results/matched.csv)

## Résultats en bits par octet

Une valeur basse indique une meilleure prédiction. Le tableau donne la
moyenne de −log₂ de la probabilité attribuée à chaque octet réellement
observé. Le total pondère les ouvrages par leur nombre d’octets de test.

| Ouvrage | Octets | Unigramme | Bigramme | Spectral | Interpolé | Trigramme | 5-gramme |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Pride and Prejudice](https://www.gutenberg.org/ebooks/1342) | 73 795 | 4,572 | 3,502 | 2,714 | 2,709 | 2,682 | 1,870 |
| [Discours de la méthode](https://www.gutenberg.org/ebooks/13846) | 69 831 | 4,646 | 3,375 | 2,646 | 2,631 | 2,550 | 1,819 |
| [Les trois mousquetaires](https://www.gutenberg.org/ebooks/13951) | 139 847 | 4,720 | 3,300 | 2,662 | 2,656 | 2,588 | 1,866 |
| [The Adventures of Sherlock Holmes](https://www.gutenberg.org/ebooks/1661) | 57 581 | 4,554 | 3,445 | 2,796 | 2,792 | 2,764 | 2,094 |
| **Ensemble** | **341 054** | **4,645** | **3,384** | **2,693** | **2,685** | **2,630** | **1,896** |

Chaque modèle est ajusté sur les premiers 80 % du livre considéré.
Les 10 % suivants déterminent les réglages. Le test porte sur les
10 % restants. On conserve les octets UTF-8 du corps de texte, après
normalisation des fins de ligne. Les octets antérieurs à la position
prédite sont disponibles, y compris au franchissement des découpes.
Les statistiques d’apprentissage restent fixes. L’expérience mesure
l’adaptation au même ouvrage et ne teste pas le transfert entre livres.

## Comment le modèle apprend

Les lignes et les colonnes de la matrice de Hankel correspondent au
mot vide ou à un octet. H[p,s] compte les occurrences de ps, et H_b[p,s]
celles de pbs. Le mot vide a N+1 positions pour N octets. La décomposition
en valeurs singulières fournit un état initial, 256 matrices de transition
et une matrice de lecture. L’apprentissage exploite donc des comptes de
sous-chaînes d’au plus trois octets. Allonger le contexte à l’inférence
compose les matrices apprises sans recueillir de comptes plus longs.

La validation retient partout le rang 64, le maximum exploré, et deux
octets de contexte, le minimum exploré. Les tableaux denses contiennent
1 065 024 coefficients, zéros inclus. Le modèle autonome réserve 1 % de
masse à l’unigramme. L’interpolation choisie réserve 1 % au bigramme.
Leurs tables de fréquences complémentaires sont exclues de ce décompte.

À rang 64, la perte de validation du modèle autonome varie de 2,58 à
2,77 bits à deux octets, de 5,19 à 5,62 à quatre et de 6,87 à 7,00
à huit. Les sorties spectrales peuvent être négatives. Sur le test à
deux octets, 15,63 % des scores bruts sont négatifs avant mise à zéro
et normalisation. Six positions nécessitent un retour complet à
l’unigramme. Ces constats ne suffisent pas à isoler la cause de la
dégradation aux contextes longs.

Le [contrôle exploratoire](sensitivity.md) applique au modèle spectral
le même poids de rappel vers le bigramme qu’au trigramme lissé.
Il atteint 2,678 bits par octet et reste derrière le trigramme sur les
quatre ouvrages. Ce contrôle a été ajouté après lecture des résultats.
Le 5-gramme dispose de statistiques plus longues. Aucune égalité de
budget mémoire ou de temps n’est imposée ici.

## Reproduction

Depuis ce dossier, le contrôle suivant vérifie les découpes, les choix
sur la grille de validation et les moyennes à partir des blocs sans
télécharger les livres.

```bash
python3 check.py results
```

Avec Python et NumPy 2.2.6, utiliser un nouveau dossier pour les livres
ou passer directement à replay.sh un dossier correspondant aux
[empreintes](books.sha256). Les versions en ligne peuvent évoluer.

```bash
bash fetch.sh /tmp/mt06-books
bash replay.sh /tmp/mt06-books
```

Le rejeu local sur les exemplaires vérifiés a reproduit les quatre CSV
octet par octet. Les tests comparent les comptages à un calcul direct
et les prédictions vectorisées à une lecture séquentielle. D’autres
bibliothèques de calcul numérique peuvent changer les derniers chiffres.
