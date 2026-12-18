# AB-14 · Une réponse correcte peut masquer la perte de la cible

[Protocole](protocol.md) · [Lean](Semantic.lean) · [Reçu](../../evidence/lean-ab14/audit.json) · [Calcul exact](check.py)

**English summary.** Two encoders have identical complete response-table
distributions under relative commands. Their optimal future accuracies are
90% and 50%. Estimating this accuracy from a table incurs at least 20
percentage points of mean absolute error in one world. A known reset with
a stable key permits decoding. Fixed tests with delayed labels distinguish
these two models using 13 labels with known polarity or 17 with unknown
polarity. No trained JEPA model or hardware performance is evaluated.

## Ce que voit l'auditeur

B et K sont des bits indépendants équitables, renouvelés à chaque épisode.
Deux commandes s=0,1 repartent du même état. Le code est (s,Z⊕s), avec
Z=B pour U et Z=B⊕K pour V. Le décodeur d'action renvoie le premier bit,
donc chaque commande est satisfaite par construction. Même en retirant
cette copie triviale de la commande, la seconde coordonnée change toujours.
Le test porte sur l'information accessible, sans simulation physique.

Voir la table complète revient à voir Z, équitable dans les deux mondes.
Toute stratégie interrogeant les deux commandes, même avec mémoire et
tirages internes, a donc la même loi de verdict. Lean vérifie l'égalité
pour une fonction de la table. L'extension à plusieurs épisodes iid suit
par produit des lois, en fixant d'abord les pièces aléatoires de l'audit.
Cette construction prolonge [AB-02](../../experiments/world_ab/README.md)
aux commandes relatives. Elle ne réfute pas la borne d'AB-13 sur les
réponses opposées. Ces deux encodeurs réussissent ce test.

La cible Y=B⊕N concerne l'état initial, N indépendant vaut 1 avec
probabilité 0,1. Lean vérifie que lire Z sous U atteint l'optimum de 90 %
et que toute prédiction randomisée depuis la table sous V réussit à 50 %.
Une estimation de ces précisions depuis la table subit au moins 20 points
d'erreur absolue moyenne dans l'un des mondes. La constante 70 % atteint
cette borne minimax sur ces deux cas (estimation_limit, estimation_tight).

## Deux moyens de lever l'ambiguïté

1. Imposer B=0 en gardant la clé K de l'épisode fournit K sous V. Son XOR
   avec la lecture initiale restitue B (reset_decode). Sous U, le reset
   fournit 0 et la même opération fonctionne. Cette lecture supplémentaire
   ne restaure aucune information dans le code initial pris isolément.
2. Collecter m couples iid (Z,Y) et compter les accords C. Sous U, C suit
   Bin(m,0,9), sous V Bin(m,0,5). Le seuil entier maximal de queue basse
   compatible avec 5 % de fausses alertes donne les résultats suivants.

| Test de défaut | Premier m à 95 % | Verdict | Risque | Puissance |
|---|---:|---|---:|---:|
| [Orientation connue](labels.csv) | 13 | C ≤ 9 | 3,4161 % | 95,3857 % |
| [Orientation inconnue](orientation.csv) | 17 | 5 ≤ C ≤ 12 | 2,2144 % | 95,0958 % |

La seconde ligne est une extension exploratoire. Inverser le bit utile
fait passer le risque du premier test à plus de 99,999 % à m=13. Le second
test utilise max(C,m−C) et protège les deux orientations. Minimalité
uniquement dans chaque famille de seuils déterministes à horizon fixe.
Ces calculs Python exacts ne font pas partie des théorèmes Lean.

## Contrôles et reproduction

La revue indépendante confirme les 64 budgets du test initial et a signalé
une ambiguïté du protocole. Pour les 16 fonctions g, [maps.csv](maps.csv)
inverse la sortie g(B,K)⊕s. Le contrôle complémentaire [input.csv](input.csv)
inverse l'entrée g(B⊕s,K). Les conventions coïncident pour 4 fonctions,
dont U et V. Les 16 précisions optimales coïncident entre conventions,
mais les tables observables peuvent changer. Ordre des bits de g selon
(B,K) = 00,01,10,11. Les resets des colonnes plus_reset conservent K.

Exécuter `python3 check.py` ici pour régénérer les quatre CSV. La convolution
entière contrôle les sommes binomiales. Pour Lean, suivre les
[prérequis](../../evidence/lean-20261218/README.md) et exécuter une copie
du script de vérification de ce dossier de preuves dans evidence/lean-ab14
depuis un arbre séparé. Aucun résultat de performance JEPA ou de supériorité
de TACM-Markov ne découle de cet exemple.
