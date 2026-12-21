# MT-11 · Choisir la longueur du contexte ou combiner plusieurs prédictions ?

**21 décembre 2026.** Sur les huit textes, adapter les poids du mélange
au contexte améliore la prédiction du prochain octet. La projection
spectrale apporte un gain supplémentaire de 0,00092 bit par octet,
environ quinze fois plus petit que le gain de l’adaptation des poids.

[Plan avant calcul](protocol.md) · [Méthode et reproduction](methods.md) ·
[Programme](mixture.py) · [Pertes par bloc et poids](results/)

## Résultat principal

Le modèle combine neuf prédictions. Il part d’un 5-gramme et ajoute
quatre contextes de 6 à 16 octets ainsi que quatre contextes fondés sur
les caractères et les mots. Les poids dépendent de la fréquence des
contextes et de la position dans le mot. Chaque livre fournit les comptes
sur ses premiers 80 %, les poids sur les 10 % suivants et le test sur les
10 % finaux. Les poids sont figés avant le test.

Pertes en bits par octet, pondérées par le nombre d’octets. Une valeur
plus faible indique une meilleure prédiction.

| Modèle | Série MT-06 | Quatre autres textes | Ensemble |
|---|---:|---:|---:|
| Nombre d’octets | 341 054 | 237 617 | 578 671 |
| Spectral, poids par contexte | 1,70202 | 2,20061 | 1,90676 |
| Fréquences, poids par contexte | 1,70318 | 2,20119 | 1,90768 |
| Spectral, poids fixes par livre | 1,71656 | 2,21276 | 1,92031 |
| Fréquences, poids fixes par livre | 1,71777 | 2,21335 | 1,92127 |
| Octets seuls, poids par longueur disponible | 1,74590 | 2,25903 | 1,95660 |
| Une seule source de poids maximal | 1,82348 | 2,37915 | 2,05165 |

Les deux critères descriptifs fixés avant mesure sont atteints.

- **Adaptation au contexte.** À sources spectrales identiques, le mélange
  local gagne sur huit textes et 565 des 570 blocs. Le gain pondéré
  atteint 0,01355 bit par octet.
- **Apport spectral.** À classes de contexte identiques, la projection
  améliore sept textes et fait égalité sur Tiny Shakespeare. Elle gagne
  321 blocs, en perd 140 et fait égalité sur 109. L’économie théorique
  est de 532 bits sur les 578 671 octets, avant tout coût du modèle.
- **Choix unique.** Retenir seulement la source dont le poids est le plus
  élevé augmente la perte sur les huit textes. Cette comparaison porte
  sur cette règle de décision précise.

## Détail par ouvrage

| Texte | Spectral local | Spectral fixe | Fréquences locales |
|---|---:|---:|---:|
| [Pride and Prejudice](results/1342-blocks.csv) | 1,710586 | 1,723943 | 1,711898 |
| [Discours de la méthode](results/13846-blocks.csv) | 1,600057 | 1,613468 | 1,601743 |
| [Les trois mousquetaires](results/13951-blocks.csv) | 1,651704 | 1,668231 | 1,652382 |
| [The Adventures of Sherlock Holmes](results/1661-blocks.csv) | 1,936913 | 1,949501 | 1,938378 |
| [Tiny Shakespeare](results/tacm-lm01-blocks.csv) | 2,582538 | 2,592672 | 2,582538 |
| [Fantine](results/lm02-fr-blocks.csv) | 1,828105 | 1,844976 | 1,828395 |
| [Alice’s Adventures in Wonderland](results/lm06-alice-blocks.csv) | 2,067874 | 2,072114 | 2,067913 |
| [Le Tour du monde en quatre-vingts jours](results/lm06-verne-blocks.csv) | 1,845241 | 1,857923 | 1,847961 |

## Quelles sources dominent ?

Les poids du mélange spectral local sont moyennés sur toutes les
positions du test. La dernière colonne indique la fréquence à laquelle
une source obtient le poids le plus élevé.

| Source | Poids moyen | Premier choix |
|---|---:|---:|
| 5-gramme | 3,70 % | 0 % |
| 6 octets | 14,11 % | 8,57 % |
| 8 octets | 13,98 % | 11,91 % |
| 12 octets | 6,59 % | 0 % |
| 16 octets | 4,48 % | 0 % |
| Six caractères terminés | 12,97 % | 1,22 % |
| Préfixe du mot courant | 17,88 % | 27,62 % |
| Mot précédent et préfixe | 19,95 % | 50,68 % |
| Deux mots précédents et préfixe | 6,35 % | 0 % |

Le préfixe isolé dégradait la prédiction dans la cascade de MT-10.
Ici il reçoit souvent le poids le plus élevé. Ces poids ne démontrent
pas à eux seuls son utilité individuelle, car plusieurs sources peuvent
produire la même distribution de rappel. Une expérience de retrait
serait nécessaire pour isoler sa contribution.

Les huit textes ont déjà servi à MT-10. Les blocs voisins ne sont pas
indépendants. Les résultats décrivent ces passages et ne mesurent ni
le transfert vers une nouvelle œuvre ni le coût de stockage des tables.
Les quatre tests techniques et le rejeu intégral ont réussi. Les 16 CSV
de pertes et de poids sont identiques au second calcul.
