# LM-08 · Une mémoire en ligne aide-t-elle encore avec un contexte long ?

[Complément anglais-français sur douze passages alignés](aligned/)

**Décision du 19 décembre 2026.** Le critère principal échoue sur Sherlock
Holmes. À 2 048 tokens, la mémoire en ligne améliore la perplexité face
au réseau brut sur trois extraits sur quatre. La contribution propre du
renouvellement des comptes est bien plus petite que celle de l'accès à
l'historique du livre.

[Protocole avant mesure](protocol.md) · [Code](run.py) ·
[Résultats agrégés](results/summary.csv) · [Scores par cible](results/scores.csv)
· [Coûts](results/costs.csv).

## Quatre ouvrages, mêmes cibles dans les deux régimes

[SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M/tree/93efa2f097d58c2a74874c7e644dbc9b0cee75a2)
reste gelé comme dans [LM-07](../lm07/). À partir du milieu de chaque
ouvrage tokenisé, les 32 768 premiers tokens alimentent une table de
fréquences. Les 4 096 suivants servent de cibles. Le contexte du réseau
croît de 1 à 256 ou de 1 à 2 048 tokens avant chaque redémarrage.
Aucune cible n'est utilisée avant sa prédiction. Il n'y a pas de segment
de calibration. Les mêmes passages sont évalués deux fois.

La perplexité est l'exponentielle de la perte moyenne en nats par token.
Une valeur plus basse est meilleure. Le gain de la dernière colonne
compare la table en ligne au réseau brut à contexte long.

| Texte Gutenberg | Brut 256 | En ligne 256 | Brut 2 048 | Fixe 2 048 | En ligne 2 048 | Gain long |
|---|---:|---:|---:|---:|---:|---:|
| [Orgueil et Préjugés, anglais](https://www.gutenberg.org/ebooks/1342) | 23,876 | 23,113 | 19,673 | 19,431 | 19,420 | 1,29 % |
| [Sherlock Holmes, anglais](https://www.gutenberg.org/ebooks/1661) | 21,712 | 21,339 | 17,121 | 17,129 | 17,129 | −0,043 % |
| [Les Trois Mousquetaires](https://www.gutenberg.org/ebooks/13951) | 23,939 | 18,458 | 18,180 | 16,195 | 16,084 | 11,53 % |
| [Discours de la méthode](https://www.gutenberg.org/ebooks/13846) | 16,748 | 12,710 | 12,683 | 11,072 | 10,883 | 14,19 % |

Les deux tables utilisent la même adaptation du poids. Seule la table en
ligne ajoute les comptes de chaque cible après observation. Face à la
table fixe à 2 048 tokens, elle réduit la perplexité respectivement de
0,058 %, 0,00033 %, 0,689 % et 1,707 %. L'écart sur Holmes est minuscule.
Si l'on conserve uniquement les positions où le réseau voit plus de
256 tokens, les gains face au réseau brut sont de 1,17 %, −0,26 %,
10,17 % et 14,06 %.

## Comment la mémoire peut perdre son influence

La mémoire q utilise les mêmes replis de trigrammes que LM-07.
Pour chaque poids b de la grille 0, 0,025, 0,05, 0,10, 0,20 et 0,40,
un prédicteur propose (1−b)p + bq où p est la loi neuronale. Ils ont
initialement la même masse. Leur moyenne pondérée prédit le prochain
token. Une fois la cible connue, la masse de chaque prédicteur est
multipliée par la probabilité qu'il lui attribuait, puis renormalisée.
Les masses persistent entre les blocs. La moyenne pondérée des six
valeurs de b est le poids effectif de la mémoire.

Le premier poids effectif est 12,92 %. Sur Holmes, au contexte long,
il tombe à 0,035 % pour la dernière cible. Le meilleur poids constant
sur cette séquence est zéro. Sur les deux textes français, le dernier
poids effectif atteint environ 20 %. La règle continue à calculer la
table même si son influence devient négligeable.

### Garantie vérifiée avec Lean

[Online.lean](Online.lean) importe
[PRNG.FiniteLaw](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/FiniteLaw.lean).
[Journal de compilation et axiomes](lean.log). Le calcul s'appuie sur
la moyenne bayésienne classique de prédicteurs, sans revendication
d'originalité.

Pour des vraisemblances de préfixe strictement positives initialisées à
un, la probabilité du chemin est la moyenne des six vraisemblances.
Elle est donc au moins égale au sixième de chacune. Les cinq théorèmes
vérifient le rapport prédictif, le poids effectif, le produit télescopique,
la borne logarithmique et son application à une séquence. La perte cumulée
dépasse celle du meilleur poids constant d'au plus **ln(6) ≈ 1,792 nat**.
Sur 4 096 cibles, le surcoût maximal de perplexité est de 0,04376 %.
La grille contient le réseau brut. Ce plafond autorise une légère perte
comme celle observée sur Holmes. Il ne garantit pas de battre le meilleur
prédicteur ni une règle qui changerait librement de poids à chaque pas.

[check.py](check.py) reconstruit les masses depuis les log-vraisemblances
cumulées et vérifie la borne sur chaque préfixe. Lean ne certifie pas
les sorties neuronales ni les arrondis en machine.

## Contrôles supplémentaires

[Plan après le résultat initial](followup.md) · [Code](controls.py) ·
[Données](results/controls.csv) · [Vérification](check_controls.py).

| Historique de la table à contexte neuronal 2 048 | Austen | Doyle | Dumas | Descartes |
|---|---:|---:|---:|---:|
| Glissant, 32 768 derniers tokens | 19,431 | 17,129 | 16,211 | 10,893 |
| Limité au contexte du réseau | 19,691 | 17,136 | 18,193 | 12,622 |

La table glissante enlève le token le plus ancien à chaque ajout. À
longueur constante, elle ne bat la table fixe que sur deux des quatre
passages. Dans le second contrôle, la mémoire et les masses des six
prédicteurs repartent avec le réseau. Sur Dumas et Descartes les gains
face au réseau brut passent alors à −0,071 % et +0,477 %. Ce contrôle
change aussi le temps d'adaptation des masses. Il suggère un rôle majeur
de l'historique supplémentaire sans isoler parfaitement cet effet.

## Coûts et limites

La table en ligne passe de 41 515–72 714 à 44 657–80 813 entrées de
compteurs selon le livre, totaux de contexte inclus. Ces nombres ne
mesurent pas la mémoire en octets. L'initialisation prend environ 60 à
65 ms. Le calcul des scores des cibles et des deux séries de poids sur
4 096 positions prend 45 à 48 ms pour cette table, contre 5,79 à 6,40 s
par passage neuronal sur quatre threads CPU. Ces durées excluent chargement
et tokenisation. Le réseau évalue des blocs avec masquage causal. La
mémoire ne calcule que la probabilité de la cible observée. Ces chiffres
ne mesurent pas la latence de génération interactive.

Quatre extraits ne permettent pas de conclure à un effet par langue.
La présence des livres dans le préentraînement est inconnue. Aucun
paramètre neuronal n'a changé. L'expérience porte sur l'inférence.

## Reproduction

Depuis ce dossier, avec Python 3.11.2, les [dépendances CPU](../../requirements.txt)
et Lean 4.8.0. Pour les preuves, préparer la révision de la bibliothèque
liée plus haut avec Mathlib compilée. Les vérifications des CSV ne
nécessitent aucun téléchargement.

```bash
python check.py results
python check_controls.py results
bash verify.sh ../../../lean-verified-research/lean
```

Pour le rejeu intégral, choisir des dossiers neufs. Les empreintes des
[livres](books.sha256) et du [modèle](../lm07/model.sha256) sont vérifiées.

```bash
python -m pip install -r ../lm07/requirements.txt
(cd ../lm07 && bash fetch.sh /tmp/lm08-model)
bash fetch.sh /tmp/lm08-books
bash replay.sh /tmp/lm08-model /tmp/lm08-books /tmp/lm08-replay
```

Dans scores.csv, p256 et p2048 sont les probabilités neuronales de la
cible. fixed et online sont les probabilités des tables. Les colonnes
f et o donnent les poids avant observation de la cible. Dans summary.csv,
after256_pct utilise les mêmes positions dans les deux régimes, en
écartant les 256 premières cibles de chaque groupe de 2 048. Le rejeu
complet sur le même CPU a reproduit scores.csv, controls.csv et summary.csv
octet pour octet. Les temps sont exclus de ce contrôle.
