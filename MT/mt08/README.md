# MT-08 · Initialisation spectrale et ajustement par gradient

**21 décembre 2026. Le critère principal à 128 pas échoue.** Sur les quatre
livres, le départ spectral devance le départ aléatoire mais reste derrière
le Transformer de MT-07 entraîné pendant huit secondes CPU. À 512 pas,
le départ spectral devance cette référence sur trois ouvrages. Le
trigramme donne une meilleure initialisation sur les quatre.

[Plan avant calcul](protocol.md) · [Méthode et reproduction](methods.md) ·
[Code](bench08.py) · [Résultats par graine](results/) · [Contrôles](test_model.py)

## Prédiction du prochain octet

Le modèle ajoute à la sortie du petit Transformer de MT-07 une table
entraînable de prédictions locales. Elle reçoit au départ les probabilités
du modèle spectral, celles d'un trigramme ou des fréquences d'octets
légèrement perturbées. L’expérience mesure donc le transfert des
prédictions spectrales vers un réseau. Les matrices d’attention conservent
leur initialisation aléatoire. Le témoin sans table utilise la projection
aléatoire d'origine.

Les valeurs sont des pertes en bits par octet. Plus la valeur est faible,
meilleure est la prédiction. Chaque ligne donne la moyenne sur trois
graines, pondérée par les 341 054 octets de test des quatre ouvrages.

| Départ | 0 pas | 32 pas | 128 pas | 512 pas | CPU médian à 512 pas |
|---|---:|---:|---:|---:|---:|
| Spectral | 2,692 | 2,693 | 2,678 | 2,566 | 4,75 s |
| Aléatoire avec fréquences unigrammes | 4,645 | 3,689 | 3,372 | 2,780 | 4,76 s |
| Trigramme | 2,631 | 2,637 | 2,626 | 2,544 | 4,78 s |
| Transformer seul | 8,214 | 4,041 | 3,484 | 2,918 | 4,24 s |

À 128 pas puis à 512 pas, le départ spectral gagne les 12 comparaisons
appariées face au départ aléatoire et perd les 12 face au trigramme.
Le gain face au départ aléatoire est donc compatible avec un avantage
des probabilités locales en général. Cette étude ne démontre aucun
avantage propre à la factorisation spectrale face au comptage direct.

## Comparaison avec la référence à huit secondes

| Livre | Spectral à 128 pas | Spectral à 512 pas | Trigramme à 512 pas | Transformer MT-07 |
|---|---:|---:|---:|---:|
| [Pride and Prejudice](results/1342.csv) | 2,708 | 2,589 | 2,577 | 2,601 |
| [Discours de la méthode](results/13846.csv) | 2,634 | 2,504 | 2,458 | 2,476 |
| [Les trois mousquetaires](results/13951.csv) | 2,642 | 2,525 | 2,505 | 2,552 |
| [The Adventures of Sherlock Holmes](results/1661.csv) | 2,782 | 2,713 | 2,700 | 2,756 |
| **Ensemble** | **2,678** | **2,566** | **2,544** | **2,581** |

Les 512 pas sont un point secondaire fixé avant le calcul. Le départ
spectral améliore alors sa propre perte initiale de 0,126 bit par octet.
Le temps médian de 4,75 s comprend la factorisation, la construction
de la table et l'ajustement, hors évaluation. Le maximum observé est
5,25 s. Les temps proviennent d'une campagne séparée de [MT-07](../mt07/).

## Limites de la comparaison

- Le Transformer seul comporte 45 424 paramètres. La table porte le
  total à 412 272 à 447 600 coefficients, ligne de secours comprise.
  Les trois modèles à table ont la même taille pour un livre donné.
- Les trois départs avec table bénéficient du comptage sur tout le
  corpus d’apprentissage avant les gradients. À 512 pas, les réseaux
  ont traité 507 904 positions échantillonnées, avec répétitions possibles.
  MT-07 a consacré 904 à 1 004 pas à son Transformer et utilise aussi
  la première position de chaque fenêtre.
- Les mêmes passages ont déjà servi aux études précédentes. Les trois
  graines ne remplacent pas un test sur de nouveaux livres. Le modèle
  à cinq octets de [MT-06](../mt06/) reste le meilleur repère en
  précision avec 1,896 bit par octet, hors comparaison de temps.
