# MT-09 · Calcul et reproduction

Le modèle réutilise le [Transformer de MT-07](../mt07/bench.py) et
la [préparation des tables de MT-08](../mt08/bench08.py). Les quatre
ouvrages sont traités séparément. Les 80 premiers pour cent de chaque
texte fournissent les fréquences et les lots d’apprentissage. Les 10 %
suivants fournissent uniquement le contexte à la frontière. Les 10 %
finaux servent au test. Les octets antérieurs de la partie test sont
visibles au fil de la prédiction, sans mise à jour des poids.

## Mélange dans l’espace des logarithmes

Pour la paire d’octets la plus récente, P est le trigramme de MT-08.
Q est soit la distribution spectrale au rang 64, soit un second
trigramme, soit P. Dans le trigramme standard, le poids du bigramme
de rappel est 10/(N+10) pour N occurrences avec successeur. Dans la
variante moins lissée, ce poids vaut 1/(N+1). Les deux ont le même
bigramme. Les paires inconnues utilisent l’unigramme pour P et Q.

À partir de l’état causal h, le réseau produit une correction C(h)
sur les 256 octets possibles et un coefficient g compris entre 0 et 1.
Le coefficient adaptatif est la sigmoïde d’une projection affine de h.
La distribution prédite est

    softmax(C(h) + log P + g × (log Q − log P)).

Avant normalisation, cela revient à multiplier P^(1−g) par Q^g puis
par exp(C(h)). Le poids g ne représente donc pas une fraction de
prédictions entièrement confiées à Q. Les deux sorties linéaires sont
initialisées à zéro, ce qui donne au départ une moyenne géométrique
normalisée de P et Q. Les tables restent fixes pour toute l’étude.

Dans le témoin global, g est la sigmoïde d’un biais appris. Dans le
témoin à une table, Q = P et g n’a aucun effet. Les quatre programmes
allouent 45 473 paramètres au réseau et à la pondération. La comparaison
entre les bras spectral adaptatif et fréquentiel adaptatif fait intervenir
le même nombre de paramètres actifs. Le témoin global neutralise les
48 poids de la projection et le témoin simple neutralise aussi son biais.

## Coûts et indicateurs

Les deux tables sont stockées sous forme de log P et de log Q − log P
en précision simple. L’index de 65 536 entiers 64 bits est inclus dans
la colonne buffer_bytes. Cette convention garde les tailles comparables,
même quand une table pourrait être omise. Les états de l’optimiseur et
les tableaux temporaires sont exclus. Les nombres de pas sont fixés.
Le temps CPU cumulé comprend la construction du modèle et des deux
tables, hors importations, lecture des fichiers, préchauffage et test.

Les trois graines emploient les mêmes tirages entre méthodes. Chaque pas
contient 32 fenêtres et 31 prédictions par fenêtre. L’évaluation reprend
les 17 à 32 octets de contexte de MT-08. Chaque octet est compté une seule
fois. Les colonnes weight_mean et weight_std décrivent la distribution
du poids de Q sur les positions du test pour une exécution.

## Reproduction

Depuis ce dossier, le contrôle agrégé utilise uniquement Python 3.

```bash
python3 check.py results
```

Le rejeu utilise NumPy 2.2.6 et PyTorch 2.7.1 CPU. Le téléchargement est
facultatif si les fichiers correspondant aux empreintes sont disponibles.
Les quatre livres sont traités en parallèle, un fil CPU par processus.

```bash
(cd ../mt06 && bash fetch.sh /tmp/mt09-books)
bash replay.sh /tmp/mt09-books
```

Le script compare les pertes et statistiques de pondération à l’identique.
Les temps CPU sont exclus. D’autres versions des bibliothèques ou d’autres
processeurs peuvent modifier les arrondis.
