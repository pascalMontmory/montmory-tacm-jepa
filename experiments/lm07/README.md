# LM-07 · Corriger un modèle préentraîné gelé à partir du début d'un livre

**19 décembre 2026.** La pondération adaptative de LM-07 échoue au critère
principal. Un témoin plus simple, le mélange direct des probabilités, réduit
la perplexité sur quatre extraits initiaux puis sur quatre extraits de fin
avec les mêmes poids. Ces mesures concernent la prédiction du prochain
token avec accès à un long extrait du même livre. Aucun paramètre neuronal
n'a été modifié. Aucun gain de vitesse d'entraînement n'est établi.

## Modèle et données

[SmolLM2-135M de HuggingFaceTB](https://huggingface.co/HuggingFaceTB/SmolLM2-135M/tree/93efa2f097d58c2a74874c7e644dbc9b0cee75a2),
134 515 008 paramètres, 49 152 tokens possibles, CPU en float32, mode
évaluation et gradients désactivés. [Révision et empreintes](model.sha256).
Ce modèle remplace le petit Transformer par caractère de [LM-06](../lm06/).
Les perplexités utilisent désormais son propre tokenizer.

Pour chaque livre, la table locale q utilise les 80 % initiaux. Elle
compte les suites de trois tokens et se replie sur les suites de deux,
puis sur les fréquences individuelles. Le segment suivant de 10 % sert
à choisir les poids. Le dernier dixième sert aux tests. Les segments
sont séparés avant tokenisation. La table reste fixe durant l'évaluation.

Le réseau p ne reçoit que le début du bloc courant, entre 1 et 256 tokens.
La table a accès à davantage de texte du même ouvrage. Le coût en données
diffère donc du modèle brut. Les contextes courts, les styles des auteurs
et les éditions peuvent affecter les gains. La présence éventuelle de ces
œuvres dans les données de préentraînement est inconnue.

## Résultat principal

[Protocole avant mesure](protocol.md) · [Grille par bloc](results/grid.csv)
· [Poids et résultats](results/summary.csv) · [Tailles et durées](results/books.csv).

Chaque valeur est une perplexité, exponentielle de la perte moyenne en
nats par token. Plus bas est meilleur. Par livre, 2 560 cibles de
calibration et 2 560 cibles de test réparties sur dix blocs distincts
dans chaque segment. La calibration choisit le meilleur poids de la grille
pour chaque méthode. Un seul passage neuronal alimente toutes les variantes.

| Texte | Brut | Global | Effectif | Adaptatif | Mélange | Température |
|---|---:|---:|---:|---:|---:|---:|
| Shakespeare | 23,212 | 22,775 | 23,128 | 23,225 | 22,914 | 23,212 |
| Fantine | 25,494 | 24,114 | 23,520 | 23,601 | 22,008 | 25,494 |
| Alice | 14,410 | 13,846 | 13,964 | 13,963 | 14,103 | 14,410 |
| Le Tour du monde en quatre-vingts jours | 24,197 | 21,181 | 21,081 | 21,187 | 18,391 | 24,197 |

Les variantes global, effectif et adaptatif multiplient p par q élevé
à la puissance b puis normalisent. L'adaptatif combine l'effectif local
du contexte et l'entropie du réseau avant correction. Le poids dépend
uniquement du préfixe et des réglages gelés. L'adaptatif devait battre le
modèle brut et le poids global sur chacun des quatre textes. Il satisfait
cette condition sur *Fantine* seulement. La calibration de température
choisit le réglage initial dans les quatre cas.

Le mélange utilise directement (1−b)p + bq. Ses poids respectifs sont
0,10, 0,40, 0,05 et 0,20. Il réduit la perplexité face au modèle brut de
1,28 %, 13,67 %, 2,13 % et 23,99 %. Il gagne dans 7, 8, 8 et 10 blocs
sur dix respectivement. Le poids global multiplicatif donne de meilleurs
résultats sur les deux extraits anglais. L'interpolation est une technique
établie. Voir [Jurafsky et Martin, chapitre 3, section 3.6.3](https://web.stanford.edu/~jurafsky/slp3/ed3bookaug20_2024.pdf#page=56).
Cette étude ne revendique pas l'invention du mélange.

## Contrôle complémentaire sur la fin des ouvrages

Le [plan complémentaire](followup.md) a été fixé après les premiers
scores et avant de calculer les [pertes de fin](results/tail.csv).
Les cinq derniers blocs par livre totalisent 1 280 cibles inédites pour
cette évaluation. Les réglages restent identiques. La colonne « autre »
utilise au même poids la table de l'autre texte de même langue. Sa taille
et son contenu changent simultanément.

| Texte | Brut | Global | Mélange | Autre | Table seule | Baisse du mélange face au brut |
|---|---:|---:|---:|---:|---:|---:|
| Shakespeare | 24,372 | 23,951 | 23,372 | 25,282 | 674,550 | 4,10 % |
| Fantine | 20,848 | 19,245 | 17,081 | 22,166 | 43,654 | 18,07 % |
| Alice | 19,048 | 18,375 | 18,485 | 19,636 | 734,519 | 2,95 % |
| Jules Verne | 20,414 | 17,244 | 14,847 | 19,350 | 39,531 | 27,27 % |

Le mélange avec la table du même livre bat les quatre modèles bruts.
En omettant les 64 premières cibles de chaque bloc, les baisses restent
de 0,82 %, 11,22 %, 1,18 % et 23,39 %. Le texte de Verne conserve une
ligne Gutenberg avant la balise de fin. En retirant tout le dernier bloc
de cet ouvrage, la baisse est de 28,64 %. Cette dernière vérification
est exploratoire. Les passages d'un livre partagent la table, le modèle
et l'auteur. Ces mesures ne constituent pas une réplication indépendante
sur de nouveaux livres et ne permettent pas de conclure à un effet de langue.

## Vérification mathématique et expérimentale

[Tilt.lean](Tilt.lean) importe
[PRNG.FiniteLaw](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/FiniteLaw.lean).
À préfixe fixé, pour un facteur positif w, le normalisateur Eₚ[w] est
positif et la loi corrigée est bien définie. Pour une cible y de
probabilité positive, sa probabilité augmente exactement si w(y) dépasse
Eₚ[w]. Un facteur constant ne change rien. Ici w = qᵇ.

Deux lemmes complémentaires portent sur le mélange. Pour 0 < b ≤ 1,
la probabilité de y augmente exactement si q(y) > p(y). Elle reste au
moins égale à (1−b)p(y). Aucun de ces résultats ne prouve un gain moyen
sur les livres. [Journal et dépendances axiomatiques](lean.log).

[check.py](check.py) vérifie la normalisation sur un exemple, compare les
trois familles aux calculs directs en probabilités et recalcule les choix
et résultats depuis les sommes de pertes. [tail_check.py](tail_check.py)
contrôle les positions disjointes, la borne du mélange et les sensibilités.
La grille principale utilise les logits en float32 et somme les pertes
en double précision. Le contrôle final travaille directement sur les
probabilités en double précision. Relecture indépendante ouverte.

## Reproduction

Depuis ce dossier, Python 3.11.2 et les [dépendances CPU](../../requirements.txt)
suffisent pour le contrôle des CSV publiés, sans poids ni connexion.
Pour la preuve, placer Lean 4.8.0 dans le PATH et préparer la bibliothèque
à la révision indiquée plus haut avec Mathlib compilée.

```bash
python check.py results
python tail_check.py results
bash verify.sh ../../../lean-verified-research/lean
```

Le rejeu neuronal demande en plus les [dépendances locales](requirements.txt),
les [poids](fetch.sh) et les quatre corpus. Les dossiers modèle et sortie
doivent être neufs. Les fichiers téléchargés sont vérifiés par SHA-256.
Le dépôt ne redistribue ni textes ni poids. [Calcul principal](run.py)
et [évaluation complémentaire](tail.py).

```bash
python -m pip install -r requirements.txt
bash fetch.sh /tmp/lm07-model
curl -fsSL https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt -o /tmp/tacm-lm01.txt
curl -fsSL https://www.gutenberg.org/cache/epub/17489/pg17489.txt -o /tmp/lm02-fr.txt
curl -fsSL https://www.gutenberg.org/cache/epub/11/pg11.txt -o /tmp/lm06-alice.txt
curl -fsSL https://www.gutenberg.org/cache/epub/800/pg800.txt -o /tmp/lm06-verne.txt
bash replay.sh /tmp/lm07-model /tmp/tacm-lm01.txt /tmp/lm02-fr.txt /tmp/lm06-alice.txt /tmp/lm06-verne.txt /tmp/lm07-replay
```

Dans grid.csv, group = 3 × classe d'effectif + classe d'entropie,
numérotées à partir de zéro. loss_sum est une somme par groupe et par
bloc. Dans tail.csv, start indique l'indice dans le segment de test et
offset le nombre de cibles déjà prédites au sein du bloc. Les cinq
colonnes de méthodes sont des sommes de pertes. Les durées de books.csv
sont indicatives et excluent le chargement du modèle et la tokenisation.

Le rejeu complet sur le même CPU a reproduit grid.csv, summary.csv et
tail.csv octet pour octet. Les chronométrages sont exclus de ce contrôle.
