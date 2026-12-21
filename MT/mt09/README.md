# MT-09 · Le signal spectral améliore-t-il un trigramme corrigé par un réseau ?

**21 décembre 2026. Le critère principal échoue.** Après 512 pas, le
mélange spectral adaptatif bat le trigramme seul sur un ouvrage sur
quatre, *The Adventures of Sherlock Holmes*. Sur les quatre fins de livres,
le trigramme seul obtient la plus faible perte moyenne des quatre variantes.

[Plan avant calcul](protocol.md) · [Méthode et reproduction](methods.md) ·
[Code](bench09.py) · [Contrôles](test_model.py) · [Mesures](results/)

## Comparaison à taille identique

Chaque variante utilise le même petit Transformer pour corriger une
prédiction locale. Le premier trigramme est commun à toutes. La seconde
source est une prédiction spectrale ou un trigramme moins lissé.
Le réseau apprend à régler le poids de cette seconde source selon le
contexte. Deux témoins permettent de mesurer ce que changent la seconde
source et le réglage par contexte. Les tables restent fixes pendant
l’apprentissage du réseau.

Le score est la moyenne des bits par octet sur trois graines, pondérée
par les 341 054 octets de test. Une valeur basse indique une meilleure
prédiction. Les temps CPU médians incluent la construction des tables
et l’ajustement, hors évaluation.

| Correction neuronale appliquée à | 128 pas | 512 pas | CPU à 512 pas |
|---|---:|---:|---:|
| Trigramme et spectral, poids adaptatif | 2,62583 | 2,54834 | 5,79 s |
| Deux trigrammes, poids adaptatif | 2,62824 | 2,55132 | 5,51 s |
| Trigramme et spectral, poids global appris | 2,63071 | 2,54593 | 5,62 s |
| Trigramme seul | 2,62623 | 2,54563 | 5,59 s |

Les deux variantes adaptatives utilisent chacune 45 473 paramètres
actifs et le même stockage de tables, entre 3,46 et 3,74 Mo par livre.
Les deux témoins réservent les mêmes espaces mais neutralisent tout ou
partie de la pondération. La comparaison porte sur un nombre de pas fixé.
Dans [MT-08](../mt08/), le trigramme entraînable avait atteint 2,54392
avec davantage de paramètres ajustables.

## Détail par ouvrage à 512 pas

| Livre | Spectral adaptatif | Deux trigrammes | Spectral global | Trigramme seul |
|---|---:|---:|---:|---:|
| [Pride and Prejudice](results/1342.csv) | 2,58370 | 2,58727 | 2,58137 | 2,58006 |
| [Discours de la méthode](results/13846.csv) | 2,46804 | 2,46442 | 2,46188 | 2,46092 |
| [Les trois mousquetaires](results/13951.csv) | 2,50913 | 2,50828 | 2,50633 | 2,50557 |
| [The Adventures of Sherlock Holmes](results/1661.csv) | 2,69561 | 2,71516 | 2,69863 | 2,70153 |

À 512 pas, le spectral adaptatif gagne 7 des 12 comparaisons appariées
face aux deux trigrammes, 6 face au spectral global et 5 face au trigramme
seul. Il devait battre les deux témoins fréquentiels sur chaque ouvrage.
Dans un calcul exploratoire retirant *Sherlock Holmes*, la moyenne du
spectral adaptatif passe à 2,51842 contre 2,51804 pour les deux trigrammes.
Le léger avantage global sur ce dernier témoin dépend donc de cet ouvrage.

## Le réseau modifie effectivement le poids du spectral

Le coefficient du signal spectral, initialisé à 0,5, atteint en moyenne
0,194 à 128 pas et 0,209 à 512 pas. La moyenne des écarts types par
exécution atteint respectivement 0,105 et 0,154. Le poids varie donc
selon la position. À 128 pas, le réglage adaptatif bat le réglage global
sur les quatre livres. À 512 pas, seul *Sherlock Holmes* conserve ce gain.
Ce coefficient agit sur des logarithmes de probabilités. Il ne mesure
pas une fraction de réponses attribuables au spectral.

Ces passages ont déjà servi aux études précédentes. Les écarts faibles
et les trois graines par livre ne permettent pas de conclure à un gain
général sur de nouveaux textes. Les cinq tests techniques passent et
le rejeu local a reproduit les 96 pertes et statistiques de pondération
à l’identique.
