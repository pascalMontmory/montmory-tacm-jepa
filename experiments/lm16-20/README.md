# LM-16 à LM-20 · Peut-on apprendre davantage en 256 mises à jour ?

**Aucune piste ne passe le seuil pratique.** LM-16 réduit la perte réservée
dans les 16 comparaisons appariées. Son gain moyen est de 0,000443 puis
0,000410 nat par octet. Le seuil fixé avant les essais était de 0,01.
Cette étude utilise le petit Transformer de [LM-01](../lm01/).
Elle n'établit aucune accélération d'un grand modèle.

![Écarts appariés par rapport au tirage indépendant](gains.svg)

## Deux séries de 56 entraînements

[Protocole](protocol.md) · [Réplication](replication.md) ·
[Résultats initiaux](results/) · [Nouveaux passages](replication/).

Un bloc causal de largeur 48, quatre têtes, MLP de largeur 96, 256 symboles,
tête prochain octet. Les deux têtes auxiliaires de LM-01 restent inutilisées.
Chaque entraînement emploie huit fenêtres de 64 cibles par pas, soit 131 072
prédictions en 256 mises à jour AdamW. Chaque série utilise quatre livres
de [LM-08](../lm08/books.sha256), avec 512 fenêtres d'entraînement et 64
fenêtres réservées par livre, séparées de plus de 4 096 octets. La deuxième
série change les initialisations et les passages dans les mêmes ouvrages.

Les gains sont la perte moyenne du témoin indépendant moins celle de la
variante, en nats par octet. Un gain positif indique une amélioration.
Les temps sont les variations médianes des ratios appariés, préparation
spécifique incluse, validation et diagnostics exclus. Le témoin obtient
2,452032 puis 2,423455 nats par octet. Les colonnes donnent dans l'ordre
la première série et sa réplication.

| Méthode | Gain initial | Gain répliqué | Victoires sur 8 | Temps CPU écoulé |
|---|---:|---:|---:|---:|
| LM-16 · Fréquences cibles | +0,000443 | +0,000410 | 8 / 8 | +5,45 % / +3,27 % |
| LM-17 · Allocation par livre | +0,002389 | +0,000562 | 4 / 4 | +5,54 % / +14,50 % |
| Témoin à quotas égaux | +0,002389 | +0,000562 | 4 / 4 | +1,07 % / +6,25 % |
| LM-18 · Permutation | +0,002707 | +0,000582 | 5 / 5 | −1,27 % / +2,40 % |
| LM-19 · Entropie | +0,000227 | +0,001087 | 5 / 4 | −0,22 % / +8,22 % |
| LM-20 · Gradients mémorisés | +0,000084 | +0,000068 | 7 / 8 | +10,31 % / +14,20 % |

Il fallait gagner au moins 0,01 nat par octet, gagner sur au moins sept
graines sur huit et rester sous 10 % de surcoût médian. Toutes les méthodes
ont été rejouées sur les nouveaux passages pour documenter leur sensibilité.
Les temps sont exploratoires sur CPU partagé, avec quatre processus par série,
des séries partiellement simultanées et des compilations Lean concurrentes.
Les graines partagent des textes. Les victoires ne constituent pas des tests
indépendants de généralisation à de nouveaux corpus.

## Ce que la bibliothèque Lean permet d'établir

[Training.lean](Training.lean) contient sept résultats vérifiés avec les
modules de [lean-verified-research](https://github.com/pascalMontmory/lean-verified-research/tree/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG).
Le [journal](lean.log) contient les empreintes et les axiomes.
Les résultats mathématiques portent sur les estimateurs avant AdamW.
Ils ne garantissent pas la trajectoire de l'optimiseur.

### LM-16 · CertifiedControl

Le gradient du biais de sortie est la prédiction moyenne p moins la
fréquence cible f du lot. Sur le corpus d'entraînement, la fréquence F est
connue. Ajouter f − F au gradient donne p − F, de même espérance sous tirage
uniforme. La correction est appliquée uniquement aux 256 biais.
Aucun octet réservé ne contribue à F.

### LM-17 · Allocation

Un pilote de 32 gradients individuels estime les dispersions par livre à
l'initialisation. Pour une contribution de variance q²/n, une place de plus
économise q²/(n(n+1)). Le code attribue une première place par livre puis
distribue les quatre autres selon ce gain. Chaque livre pèse un quart.
Le calcul aboutit à deux places par livre sur les 16 graines. Les pertes
coïncident avec le témoin à quotas égaux aux quatre évaluations. La borne
Lean concerne l'objectif de variance déclaré, dont les coefficients estimés
peuvent évoluer au cours de l'entraînement.

### LM-18 · FiniteDynamics

Une permutation préserve la moyenne d'une fonction fixée sur un ensemble
uniforme. Le modèle parcourt une fois chacune des 2 048 fenêtres. Une fois
les paramètres mis à jour, la preuve de permutation ne fournit plus une
égalité entre trajectoires. Le gain initial diminue sur les nouveaux passages.

### LM-19 · Entropy

La loi de tirage mélange à parts égales la loi uniforme et une loi
proportionnelle à l'entropie empirique des octets cibles de la fenêtre.
L'entropie est bornée par log 256. La pondération inverse 1/(N p) ramène
l'espérance à la moyenne uniforme. Cette entropie mesure la diversité des
octets sans utiliser les prédictions du modèle.

### LM-20 · PredictableControl

Une table de 2 048 × 256 valeurs mémorise le dernier gradient du biais par
fenêtre. Avant de mettre à jour la table, on retranche au gradient la moitié
de la différence entre les moyennes mémorisées du lot et de toute la table.
Le centrage conditionnel suppose que la table est fixée avant le tirage.

## Pourquoi la baisse de variance ne suffit pas

À chaque évaluation, on recalcule les gradients individuels du biais des
2 048 fenêtres aux mêmes poids, avec et sans correction. Voici la réduction
moyenne de la somme des variances par coordonnée au pas 256.

| Méthode | Première série | Réplication |
|---|---:|---:|
| LM-16 | 79,01 % | 75,88 % |
| LM-20 | 43,61 % | 43,44 % |

Ces chiffres ne portent que sur le biais. Ils ne mesurent ni le bruit du
gradient complet ni le nombre de pas économisés. Le checkpoint SmolLM2-135M
de LM-07 a une tête sans biais, vérifiée par `model.lm_head.bias is None`.
Un transfert demanderait une correction sur d'autres paramètres.

## Reproduction depuis ce dossier

PyTorch CPU 2.7.1, fichiers vérifiés de LM-08, Lean 4.8.0 et Mathlib
construite dans la bibliothèque sœur. Choisir deux dossiers de sortie neufs.

```bash
python plot.py --check
bash verify.sh ../../../lean-verified-research/lean
bash replay.sh /tmp/lm08-books /tmp/lm16-first 101 0
bash replay.sh /tmp/lm08-books /tmp/lm16-second 201 -65536
```

[Entraînement](train.py) · [Vérification et critères](check.py) · [Figure](plot.py).
