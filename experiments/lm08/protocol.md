# LM-08 · protocole du 19 décembre 2026 avant mesures

Tester une mémoire qui évolue pendant la lecture de quatre nouveaux
ouvrages. Même SmolLM2-135M gelé et même tokenizer que LM-07. Livres
Gutenberg 1342, 1661, 13951 et 13846, texte entre balises, sans tokens
spéciaux. À partir du milieu de chaque suite de tokens, lire 32 768
tokens pour initialiser les comptes locaux, puis prédire les 4 096
suivants. Aucun ajustement sur un segment de calibration.

Même cible et même préfixe de mémoire pour les deux régimes. Le réseau
repart tous les 256 ou 2 048 tokens en utilisant le token immédiatement
précédent comme première entrée. Il voit donc respectivement 1 à 256 ou
1 à 2 048 tokens de contexte. La mémoire conserve les comptes à travers
les redémarrages. Rapporter aussi les positions de contexte long > 256.

Loi locale de LM-07 (repli 10, un pseudo-compte uniforme total à l'ordre
un). Table fixe à la fin de l'initialisation ou mise à jour après chaque
cible. Mélanges de probabilités avec poids 0, 0,025, 0,05, 0,10, 0,20,
0,40. Pour chaque mémoire et régime, attribuer initialement 1/6 à chaque
expert, prédire par moyenne pondérée, puis multiplier sa masse par la
probabilité attribuée à la cible et normaliser. Aucun redémarrage de ces
poids. Le poids effectif est une moyenne continue, sans seuil binaire.

Critère descriptif exigeant. À contexte long, la mémoire en ligne doit
battre le réseau brut sur chacun des quatre extraits et la table fixe
avec la même règle bayésienne sur au moins trois. Comparer les pertes
moyennes par token. Montrer les perplexités, le poids effectif, le regret
face au meilleur poids constant a posteriori et les coûts. Rapporter la
taille de la table et la latence CPU hors téléchargement et tokenisation.
Les quatre livres ne suffisent pas à établir un effet par langue. Aucune
hypothèse sur leur présence au préentraînement.
