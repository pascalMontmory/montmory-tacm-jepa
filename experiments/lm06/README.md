# LM-06 · Quand faut-il faire confiance aux fréquences locales ?

**Décision du 19 décembre 2026.** Les quatre critères de la première
campagne passent. Trois sur quatre passent sur les deux nouveaux livres.
Sur Jules Verne, l'avantage sur le poids global reste incertain.
La calibration améliore les prédictions face au poids fixe sur les quatre
livres. L'intérêt spécifique de réentraîner le réseau reste à démontrer.

## Résultats sur texte inédit pour chaque modèle

128 entraînements CPU et 32 évaluations supplémentaires sans mise à jour.
Perte du prochain caractère en nats, moyenne de huit graines par livre.
Une valeur plus basse indique une meilleure prédiction.

| Livre | Référence | Global | Effectif | Adaptatif | Après entraînement |
|---|---:|---:|---:|---:|---:|
| Shakespeare | 2,147555 | 2,138534 | 2,130744 | 2,132313 | 2,132372 |
| Fantine | 1,923021 | 1,923021 | 1,922884 | 1,922337 | 1,922502 |
| Alice | 1,911313 | 1,903764 | 1,904530 | 1,901171 | 1,901329 |
| Le Tour du monde en quatre-vingts jours | 1,945269 | 1,944976 | 1,945174 | 1,944661 | 1,944716 |

Différences adaptatif moins témoin. Une borne supérieure négative satisfait
le critère annoncé. Test de Student apparié unilatéral sur huit graines,
Bonferroni à 5 % pour les quatre comparaisons de chaque campagne séparément.

| Livre | Écart référence | Borne haute | Écart global | Borne haute |
|---|---:|---:|---:|---:|
| Shakespeare | −0,015242 | −0,013126 | −0,006222 | −0,004219 |
| Fantine | −0,000685 | −0,000530 | −0,000685 | −0,000530 |
| Alice | −0,010142 | −0,009226 | −0,002593 | −0,001495 |
| Le Tour du monde en quatre-vingts jours | −0,000608 | −0,000291 | −0,000315 | +0,000178 |

### Que gagne-t-on réellement ?

- Face au poids fixe, l'adaptatif gagne les 32 paires. La perplexité
  calculée à partir de la perte moyenne baisse de 1,51 % sur Shakespeare,
  0,068 % sur Fantine, 1,01 % sur Alice et 0,061 % sur Jules Verne.
  Le modèle adaptatif a accès à un segment de calibration supplémentaire.
- Face au poids global, qui dispose des mêmes données, il gagne 30 paires.
  Les deux témoins coïncident sur Fantine. Sur Shakespeare, la fréquence
  seule donne une perte plus faible que l'ajout de l'entropie.
- Garder le réseau de référence et modifier les poids de la table en
  inférence retrouve respectivement 99,6 %, 75,9 %, 98,4 % et 91,0 %
  du gain moyen. Ce rapport descriptif divise la réduction de perte après
  entraînement par celle obtenue avec réentraînement. Les gains sont
  petits, surtout en français. Face à ce contrôle, l'adaptatif entraîné
  gagne seulement 19 paires sur 32.
- Au niveau d'entropie le plus élevé, les écarts adaptatif moins référence
  valent environ −0,00861, −0,00143, −0,02650 et −0,00256 nat. Sur Alice,
  l'écart pour les contextes les plus prévisibles est de +0,00006 nat.
  Ces comparaisons par groupe restent exploratoires.

Selon le livre, la préparation adaptative prend en moyenne 0,048 à 0,317 s
contre 0,007 à 0,026 s pour la référence. L'entraînement des variantes
prend environ 3,09 à 3,27 s, avec quatre processus CPU concurrents.
Aucune économie de calcul établie. Les graines mesurent la variabilité
sur quatre découpages fixes. Cette étude ne permet pas de généraliser
à une langue entière ou aux grands modèles.

## Ce qui change dans le modèle

Une table de trigrammes estime la distribution q du prochain caractère à
partir des deux derniers caractères. Quand le contexte est peu fréquent,
la table se rapproche d'une distribution fondée sur le dernier caractère.
Le Transformer ajoute une correction à ces prévisions. Le score pour
chaque caractère est le score neuronal plus **b × log q**. Au premier
caractère prédit de chaque fenêtre, le réseau travaille seul.

Un poids b inférieur à 1 aplatit la distribution statistique. Un poids
supérieur à 1 la concentre. La surprise attendue est l'entropie de la
table avant d'observer la cible. Un contexte très prévisible a une
entropie basse. La règle s'adapte au contexte, ses paramètres restent
fixés pendant l'apprentissage. Le code calcule toujours toutes les
prédictions. Il ne supprime aucune mise à jour.

| Méthode | Choix du poids |
|---|---|
| Référence LM-02 | Toujours 1, avec le même repli que dans [LM-02](../lm02/) |
| Global | Un poids commun à tous les contextes |
| Effectif | Quatre poids selon le nombre d'occurrences du contexte |
| Adaptatif | Douze poids selon l'effectif et l'entropie |
| Après entraînement | Poids adaptatifs appliqués au réseau de référence sans le réentraîner |

Le [protocole initial](protocol.md) définit les seuils et les tests.
[La réplication](replication.md) est spécifiée après la première campagne
et avant les essais sur les deux nouveaux ouvrages. Pour chaque ouvrage,
80 % du texte servent à l'entraînement, 10 % à la calibration et 10 %
au test. Les comptes utilisent uniquement les lots d'entraînement.
La calibration minimise la perte de la table seule sur 21 valeurs de b.
Elle utilise toutes les positions disposant de deux caractères précédents.
Les poids sont recalculés séparément sur chaque livre. Le réseau reçoit
409 600 cibles par entraînement. Les quatre méthodes entraînées partagent
initialisation et fenêtres au sein de chaque graine.

## Portée de la preuve

[Gate.lean](Gate.lean) importe
[PRNG.FiniteLaw](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/FiniteLaw.lean).
Sur une loi finie, si chaque groupe fin minimise sa perte sur la grille,
la moyenne pondérée de ces minima ne dépasse pas celle d'une règle qui
regroupe plusieurs classes. Le choix global et le poids 1 sont admissibles.
La garantie vise la table seule sur les données de calibration.

Le second lemme borne l'écart de test à partir de deux hypothèses sur les
écarts entre calibration et test. Ces hypothèses ne sont pas garanties.
Le dernier lemme donne un renversement pour deux caractères si le résultat
observé change. Les preuves ne certifient ni les flottants ni la qualité du
réseau après entraînement. [Compilation et axiomes](lean.log).

## Vérification et reproduction

[Code](run.py) · [Contrôles](check.py) · [Seconde implémentation du calcul de grille](audit.py).
Les deux livres de chaque campagne ont les codes en et fr dans les CSV.

| Campagne | Pertes finales et durées | Poids et pertes de calibration |
|---|---|---|
| Shakespeare et Fantine | [raw.csv](results/raw.csv) | [weights.csv](results/weights.csv) |
| Alice et Le Tour du monde en quatre-vingts jours | [raw.csv](replication/raw.csv) | [weights.csv](replication/weights.csv) |

Dans les mesures de test, first contient la somme des pertes en début de
fenêtre. n0 à n2 et s0 à s2 sont les effectifs et les sommes des pertes
pour les trois classes d'entropie restantes. La ligne post réutilise le
modèle de référence. Elle n'ajoute aucun entraînement. Dans weights.csv,
group est trois fois la classe d'effectif plus la classe d'entropie.
Les classes sont numérotées à partir de zéro. Les sommes de pertes utilisent
la grille en double précision avant passage des coefficients en float32.

Depuis ce dossier, avec Python 3.11.2, les [dépendances](../../requirements.txt),
Lean 4.8.0 et la bibliothèque à la révision indiquée avec Mathlib compilée,
lancer les commandes suivantes. Chaque nouveau dossier de rejeu doit être
absent au départ. Les empreintes SHA-256 fixent les éditions attendues.

```bash
bash verify.sh ../../../lean-verified-research/lean
python check.py results
python check.py replication
curl -fsSL https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt -o /tmp/tacm-lm01.txt
curl -fsSL https://www.gutenberg.org/cache/epub/17489/pg17489.txt -o /tmp/lm02-fr.txt
curl -fsSL https://www.gutenberg.org/cache/epub/11/pg11.txt -o /tmp/lm06-alice.txt
curl -fsSL https://www.gutenberg.org/cache/epub/800/pg800.txt -o /tmp/lm06-verne.txt
python audit.py results /tmp/tacm-lm01.txt /tmp/lm02-fr.txt
python audit.py replication /tmp/lm06-alice.txt /tmp/lm06-verne.txt
bash replay.sh /tmp/tacm-lm01.txt /tmp/lm02-fr.txt /tmp/lm06-first
bash replay.sh /tmp/lm06-alice.txt /tmp/lm06-verne.txt /tmp/lm06-new
python check.py /tmp/lm06-first
python check.py /tmp/lm06-new
```

Le second calcul réutilise le chargement, le tirage des indices et le
logarithme PyTorch. Il reconstruit les comptes avec NumPy puis cherche
les minima par position avec SciPy. Relecture indépendante ouverte.
