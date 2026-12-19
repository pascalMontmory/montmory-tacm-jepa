# LM-08 · Le gain dépend-il de la langue ?

Sur les dix passages où les indications de langue sont cohérentes tout
au long de la lecture, la mémoire aide davantage la version française
dans **dix cas sur dix**. Le résultat vaut pour SmolLM2-135M gelé, son
tokenizer, cette mémoire et ces extraits. Il ne démontre pas une propriété
intrinsèque du français.

[Protocole avant mesure](protocol.md) · [Calcul](compare.py) ·
[Résultats bruts](paired.csv) · [Diagnostic de langue](language.csv) ·
[Recalcul](check.py).

## Comparaison à contenu aligné

Douze départs espacés de 10 000 lignes dans
[OPUS Books anglais-français](https://huggingface.co/datasets/Helsinki-NLP/opus_books/tree/1f9f6191d0e91a3c539c2595e2fe48fc1420de9b/en-fr).
Les deux versions utilisent les mêmes lignes, de 31 à 40 par passage.
La table reçoit les 1 024 paires de lignes qui précèdent. Les comptes
sont actualisés après chaque prédiction comme dans [LM-08](../).
Le réseau voit le premier token du passage puis les tokens déjà lus,
sans redémarrage. Chaque paire a le même poids dans les moyennes.

Après inspection des données, deux anomalies ont motivé un contrôle
de sensibilité. [language.py](language.py) compte des mots fréquents
anglais et français par tranche de 128 lignes du préfixe puis sur la
cible. À la ligne 24 000, les langues changent dans le préfixe.
À la ligne 74 000, les deux colonnes semblent inversées sur l'ensemble
du segment. Cette heuristique ne certifie pas la qualité des traductions.

| Sélection | Gain relatif anglais | Gain relatif français | Gain plus fort en français |
|---|---:|---:|---:|
| Colonnes telles que fournies | 1,03 % | 2,93 % | 11/12 |
| Sans les deux anomalies | 0,76 % | 3,25 % | 10/10 |
| Avec la paire inversée réattribuée, sans le préfixe mixte | 0,84 % | 3,37 % | 11/11 |

Le gain relatif est la baisse de la somme des pertes logarithmiques
divisée par la somme initiale pour chaque extrait. Les mêmes classements
sont obtenus en baisse absolue de bits par caractère et en baisse
relative de perplexité par token.

| Moyenne sur les dix paires cohérentes | Anglais | Français |
|---|---:|---:|
| Tokens pour 100 caractères | 23,28 | 35,84 |
| Perte initiale en bits par caractère | 1,102 | 1,676 |
| Baisse en bits par caractère | 0,0083 | 0,0542 |
| Baisse de perplexité par token | 2,44 % | 9,78 % |

Les caractères sont comptés après décodage des tokens cibles, premier
token exclu. La comparaison par caractère réduit la dépendance de l'unité
de mesure au tokenizer. Le découpage modifie toujours les contextes, les
effectifs de la table et la difficulté de prédiction. Le modèle part
d'une perte supérieure en français. L'expérience ne sépare pas langue,
sens de traduction, corpus de préentraînement, longueur du préfixe en
tokens et découpage. Les passages ne sont pas douze ouvrages indépendants.
Aucune différence universelle entre langues ne peut en être déduite.

## Reproduction

Le contrôle des agrégats publiés utilise seulement Python. Le rejeu complet
demande l'environnement de LM-08, le même modèle et DuckDB 1.3.2.
Le fichier Parquet est vérifié par empreinte dans le script. Le dépôt
ne redistribue pas les traductions. Choisir des fichiers de sortie neufs.

```bash
python check.py .
python -m pip install duckdb==1.3.2
curl -fsSL https://huggingface.co/datasets/Helsinki-NLP/opus_books/resolve/1f9f6191d0e91a3c539c2595e2fe48fc1420de9b/en-fr/train-00000-of-00001.parquet -o /tmp/lm08-enfr.parquet
mkdir /tmp/lm08-pairs
python compare.py /tmp/lm08-model /tmp/lm08-enfr.parquet /tmp/lm08-pairs/paired.csv
python language.py /tmp/lm08-enfr.parquet /tmp/lm08-pairs/paired.csv /tmp/lm08-pairs/language.csv
python check.py /tmp/lm08-pairs
```
