# Transférer des probabilités au réseau neuronal

Le code réutilise le [calcul spectral](../mt06/measure.py) et le
[Transformer causal](../mt07/bench.py). Chaque livre est découpé en
octets aux mêmes frontières que dans les deux études précédentes.
Seuls les premiers 80 % servent à construire la table et à entraîner
les réseaux. Le test porte sur les derniers 10 %. Les octets antérieurs
à la frontière peuvent être lus comme contexte.

## Construction de la table

Une ligne de 256 logits est allouée pour chaque paire d’octets ayant au
moins un successeur dans l’apprentissage. La ligne zéro, fixe, représente
l’unigramme lissé pour toutes les autres paires. C'est une différence
avec MT-06 qui pouvait extrapoler sur une paire absente. La première
position de chaque fenêtre de formation est exclue de la perte dans
les quatre bras, puisqu’elle n’offre pas deux octets.

Le départ spectral calcule les états produits par les deux transitions
de MT-06 au rang 64, applique la lecture, annule les scores négatifs et
normalise. Une masse de 1 % est réservée à l’unigramme. Le départ trigramme
utilise les fréquences conditionnelles et ajoute dix observations de
l’ordre inférieur à chaque niveau. Le départ aléatoire perturbe les
logarithmes des fréquences unigrammes avec un bruit gaussien d’écart
type 0,01 avant normalisation.

Les trois tables sont initialisées avec le logarithme des probabilités
obtenues. Les matrices spectrales peuvent alors être libérées. Le
transfert porte sur les sorties du modèle spectral. Les mises à jour
par gradient modifient ensuite les lignes de table et le Transformer.

## Ajustement par gradient

À la position i, le réseau additionne une ligne de la table et les
logits produits par le Transformer causal. Après softmax, cela revient
à multiplier la distribution locale par une correction positive puis
à renormaliser. Initialiser à zéro les poids et le biais de la projection
finale donne exactement la distribution locale au départ, à l’arrondi
près. Le Transformer seul conserve sa projection initiale aléatoire.

À chaque pas, les quatre méthodes utilisent les mêmes 32 fenêtres par
graine avec 31 prédictions par fenêtre. AdamW ajuste le Transformer et
SGD met à jour les lignes de table avec gradients creux. Les tirages
et l’initialisation du réseau ont des générateurs séparés. Le test
évalue chaque octet une fois avec 17 à 32 octets de contexte causal.
Il ne sert ni à choisir un point d’arrêt ni à modifier les poids.

## Vérification

Depuis ce dossier, le calcul des moyennes utilise uniquement Python 3.

```bash
python3 check.py results
```

Le rejeu utilise NumPy 2.2.6 et PyTorch 2.7.1 CPU, avec un processus à
un fil par livre. Le téléchargement est facultatif si les fichiers
vérifiés de MT-06 sont déjà disponibles.

```bash
(cd ../mt06 && bash fetch.sh /tmp/mt08-books)
bash replay.sh /tmp/mt08-books
```

Le script compare les pertes au niveau de chaque livre, graine, méthode
et étape. Les temps sont exclus de ce contrôle. D’autres versions des
bibliothèques ou d’autres processeurs peuvent modifier les arrondis.

Le rejeu local a reproduit les 192 pertes à l’identique. Les quatre tests
de transfert, de causalité et d’initialisation ont réussi.
