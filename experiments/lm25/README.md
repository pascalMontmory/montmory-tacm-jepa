# LM-25 · Une mémoire de chiffres aide-t-elle le classement contrastif ?

[Protocole](protocol.md) · [Calcul CPU](run.py) · [Classement](check.py) ·
[Prédictions](results/predictions.csv) · [Temps](results/costs.json)

## Portée de la comparaison

Le [travail de Tan et al.](https://arxiv.org/abs/2609.37041) compare la
probabilité d'une même continuation sous deux descriptions de sa qualité.
Ici, on adapte ce contraste à deux choix de chiffres sur SmolLM2-135M gelé.
Les opérations, la mise en forme et la recopie du premier chiffre sont
imposées. Les exemples sont synthétiques. Le résultat ne mesure ni la
génération libre d'une preuve ni les performances sur MATH500.

Par exemple, pour (3 + 2) − 1, le modèle complète « 3 + 2 = x » puis
« x − 1 = y ». On évalue y = 4 et, séparément, la paire (5, 4).
La colonne de chaque méthode dans le CSV donne x/y. La branche −1 dans
[scores.csv](results/scores.csv) correspond au choix de x. Les branches
0 à 9 correspondent au choix de y pour chaque valeur possible de x.
Les cinq scores neuronaux sont des logarithmes naturels de probabilités.
La dernière colonne donne la probabilité Q avant correction.

La mémoire reprend la table de [LM-08](../lm08/) et le produit de
[LM-07](../lm07/) à exposant fixe. Elle reçoit les lignes de calcul du
modèle brut après chaque question, erreurs comprises. Ses deux derniers
jetons avant une décision sont toujours le signe égal précédé d'une espace,
puis une espace. Q est donc identique pour les deux décisions et toutes
les branches d'un problème. Elle renseigne sur les habitudes du modèle,
sans distinguer les opérations. Le vérificateur reconstruit Q à partir des
comptages passés et contrôle les 11 000 lignes avant de comparer les choix.

## Budget de calcul

Le calcul partagé couvre les onze préfixes de chaque problème, même ceux
qui seraient élagués. Chaque classement principal exploite dix candidats
puis trente. Les contextes supplémentaires ont un coût. Le brut traite
30 000 jetons en 35,0 s. Le contraste et l'hybride réutilisent cette passe
et ajoutent deux passes de 43 200 jetons chacune, soit 139,2 s au total
sur quatre fils CPU. Les temps incluent la tokenisation et excluent le
chargement du modèle, la table et le classement. Les témoins neutres
utilisent deux autres passes. Aucune égalité de temps mural n'est supposée.

Un contrôle exploratoire conserve dix branches au lieu de trois pour
le brut et la mémoire. Il exploite tous les scores disponibles en une
passe par contexte, ce qui donne à ces méthodes la plus grande largeur
possible dans cette grammaire.

## Vérification hors ligne et reproduction

Depuis ce dossier, le contrôle des résultats ne demande que Python 3.

```bash
sha256sum -c protocol.sha256
python3 test_lm25.py
python3 check.py results
```

Pour refaire les passes neuronales dans un environnement avec PyTorch
2.7.1 CPU, NumPy 2.2.6 et les dépendances de LM-07, utiliser deux dossiers
neufs. Les empreintes des poids sont vérifiées par le chargeur de LM-07.
Les temps dépendent de la machine. Le script compare les prédictions.

```bash
python -m pip install -r ../lm07/requirements.txt
(cd ../lm07 && bash fetch.sh /tmp/lm25-model)
bash replay.sh /tmp/lm25-model /tmp/lm25-repeat
```

## Résultat du 21 décembre 2026

**Critère principal manqué.** Sur les 100 questions, les deux étapes
sont justes chaque fois que la réponse finale est correcte.

| Méthode | Réponses justes | Gains de l'hybride face à cette méthode | Pertes |
|---|---:|---:|---:|
| Brut | 80 | 1 | 3 |
| Mémoire | 77 | 1 | 0 |
| Contraste | 81 | 0 | 3 |
| Hybride | 78 | 0 | 0 |
| Neutre | 81 | 0 | 3 |
| Neutre avec mémoire | 78 | 0 | 0 |

Les témoins neutres donnent exactement les mêmes paires de chiffres
que leurs variantes contrastives sur les 100 questions. Tous deux
corrigent le cas 72, où (9 − 1) − 3 vaut 5. On ne peut attribuer ce
gain au sens des adjectifs. La mémoire introduit trois erreurs, aux
indices 1, 5 et 49. Dès la deuxième question, elle fait préférer 0 à 1
pour (5 − 3) − 1. Élargir le faisceau à dix conserve les totaux de
80 et 77. Sur ce flux unique, rien ne justifie d'ajouter cette mémoire
au contraste. Une mémoire qui distingue les opérandes demanderait
une nouvelle expérience indépendante.
