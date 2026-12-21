# MT-10 · De l’octet aux groupes de mots

**21 décembre 2026.** La hiérarchie spectrale dépasse le 5-gramme sur les
quatre premiers livres. Son avantage propre reste faible. Sur quatre autres
textes, la version simplifiée améliore la hiérarchie fréquentielle trois
fois et obtient une égalité. Un témoin qui compte directement les suites
de 6 à 16 octets garde la meilleure moyenne sur cette seconde série.

[Plan initial](protocol.md) · [Méthode et reproduction](methods.md) ·
[Calcul](hierarchy.py) · [Résultats et grilles](results/) · [Contrôles](test_model.py)

## Étude principale

Le modèle prédit l’octet suivant sans gradient. Il part du 5-gramme
de MT-06 puis combine quatre contextes. Ils décrivent les six derniers
caractères, le préfixe du mot en cours, puis ce préfixe précédé d’un
ou de deux mots terminés. La projection spectrale réduit la dimension
des distributions de sortie de chaque niveau. Le témoin fréquentiel
conserve les mêmes clés sans projection. Un second témoin utilise les
6, 8, 12 et 16 derniers octets. Les valeurs sont en bits par octet,
une perte plus faible indiquant une meilleure prédiction.

| Livre | 5-gramme | Octets longs | Hiérarchie fréquentielle | Hiérarchie spectrale |
|---|---:|---:|---:|---:|
| [Pride and Prejudice](results/1342.csv) | 1,8702 | 1,7789 | 1,7857 | 1,7843 |
| [Discours de la méthode](results/13846.csv) | 1,8190 | 1,6438 | 1,6781 | 1,6760 |
| [Les trois mousquetaires](results/13951.csv) | 1,8659 | 1,7111 | 1,7264 | 1,7282 |
| [The Adventures of Sherlock Holmes](results/1661.csv) | 2,0944 | 2,0129 | 2,0139 | 2,0113 |
| **341 054 octets** | **1,8958** | **1,7629** | **1,7779** | **1,7774** |

Le critère de faisabilité est atteint. Le critère d’avantage spectral
sur les quatre livres échoue sur Dumas. Le signal le plus net vient
de l’allongement du contexte. La projection réduit la perte pondérée
de seulement 0,00044 bit par octet face au même modèle sans projection.

## Pourquoi retirer le préfixe isolé ?

Dans la hiérarchie spectrale, la perte moyenne après les six derniers
caractères est de 1,7841. Elle monte à 2,0340 après l’ajout du préfixe
isolé, puis redescend à 1,7970 avec le mot précédent et à 1,7774 avec
les deux mots précédents. Ces quatre contextes ont été rencontrés
à l’apprentissage pour respectivement 86,1 %, 97,2 %, 67,4 % et 26,8 %
des positions. Un préfixe fréquent peut être très court et prendre
trop de poids au détriment d’un contexte plus informatif.

Le [contrôle exploratoire](sensitivity.md) retire seulement le deuxième
niveau. Sur les mêmes livres et à réglages inchangés, la perte passe à
1,7596 avec projection et 1,7628 sans projection. Ce choix a été motivé
par les scores de test. Les [mesures](results/ablation.csv) restent
séparées du résultat principal.

## Confirmation sur quatre autres textes

Le [plan de confirmation](confirmation.md) fixe le rang et les poids
avant mesure. Les deux variantes linguistiques excluent le préfixe isolé.
Chaque texte sert à apprendre son propre modèle, puis sa fin est réservée
au test. Ces textes de LM-07 n’ont pas servi au choix des niveaux.

| Texte | 5-gramme | Octets longs | Fréquences | Spectral |
|---|---:|---:|---:|---:|
| Tiny Shakespeare | 2,7040 | 2,6505 | 2,6801 | 2,6801 |
| Fantine | 2,0132 | 1,9019 | 1,8952 | 1,8922 |
| Alice’s Adventures in Wonderland | 2,1860 | 2,1526 | 2,1703 | 2,1694 |
| Le Tour du monde en quatre-vingts jours | 2,0376 | 1,9357 | 1,9238 | 1,9203 |
| **237 617 octets** | **2,3529** | **2,2754** | **2,2864** | **2,2848** |

La [confirmation](results/confirmation.csv) manque le seuil de quatre
gains stricts à cause de l’égalité sur Shakespeare. L’écart pondéré entre
les deux hiérarchies est de 0,00157 bit par octet. La variante spectrale
devance les octets longs sur Hugo et Verne et perd sur les deux textes
anglais. Ce petit échantillon ne permet pas de conclure à un effet de
langue. Les temps et tailles des tables ne sont pas égalisés.

Les quatre tests techniques et le rejeu complet ont réussi. Les dix CSV
ont été reproduits octet par octet sur la machine de mesure.
