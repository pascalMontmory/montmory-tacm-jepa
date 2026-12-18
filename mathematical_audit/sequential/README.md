# AB-15 · Quand peut-on arrêter la collecte des cibles futures ?

[Protocole](protocol.md) · [Lean](Curtail.lean) · [Résultats exacts](summary.csv) · [Compilation](../../evidence/lean-ab15/audit.json)

**English summary.** For the fixed AB-14 tests, stopping as soon as every
completion agrees preserves each verdict, regardless of the data law.
At unknown fixed orientation, the mean drops from 17 labels to 14.36
(useful) or 12.30 (masked). One additional decision at eight labels can
lower cost further but breaks the 5% false alarm target at 89% agreement.

## Recommandation

Conserver le verdict [AB-14](../semantic/README.md) et demander les cibles
une par une. Après c accords avec r cibles restantes, le compteur final
appartiendra à [c,c+r]. Si cet intervalle est inclus dans la zone de défaut,
déclarer le défaut. S'il en est disjoint, conclure en faveur du code utile.
Sinon continuer. Les zones de défaut sont [0,9] à 13 et [5,12] à 17.

Lean établit la validité et la nécessité du critère pour une zone non vide
(sound, necessary), la borne sur les accords restants (feasible) et
l'équivalence du verdict récursif au verdict fixe pour chaque suite (identical).
Toutes les valeurs entre 0 et r sont réalisables en plaçant autant de vrais
puis des faux. Cette observation relie la nécessité arithmétique aux suites.
La preuve ne suppose aucune indépendance. Les probabilités ci-dessous
dépendent en revanche du modèle.

## Modèle et coût moyen

Les accords entre le bit du code et la cible sont iid. Leur probabilité vaut
90 % sous U, ou 10 % si l'orientation est inversée et fixe dans le test à 17.
Sous V elle vaut 50 %. L'erreur sous U est une fausse alerte, celle sous V
un défaut manqué. On compte les étiquettes obtenues séquentiellement, sans
préchargement ni estimation du temps d'entraînement.

| Budget | Règle | Moyenne U | Moyenne V | Erreur U | Erreur V |
|---:|---|---:|---:|---:|---:|
| 13 | Arrêt certain | 10,99 | 7,86 | 3,42 % | 4,61 % |
| 13 | Lecture à 7 | 9,29 | 7,28 | 4,58 % | 4,46 % |
| 17 | Arrêt certain | 14,36 | 12,30 | 2,21 % | 4,90 % |
| 17 | Lecture à 8 | 11,68 | 9,69 | 4,92 % | 4,33 % |

Le pire coût reste 13 ou 17. Les lectures supplémentaires s'appliquent
uniquement si le verdict reste ouvert. À 7, conclure V pour au plus 4
accords et U pour 7. À 8, utiliser le plus grand des deux compteurs
accords et désaccords, conclure V pour au plus 5 et U pour 8. Sinon
poursuivre l'arrêt certain. Cette recherche minimise la plus grande moyenne
sur les mondes du protocole parmi [1 692 configurations au total](search.csv).
La revue indépendante retrouve les deux politiques. Il s'agit de décisions
sur un compteur, sans avantage démontré d'un modèle markovien appris.

## Fragilité

Le [contrôle exploratoire après sélection](stress.csv) garde les règles
inchangées. À 89 % d'accords sous U, les lectures à 7 et 8 produisent
6,01 % et 6,46 % de fausses alertes. L'arrêt certain donne 4,64 % et
3,21 %. À 85 %, même les tests fixes dépassent 5 %. Préserver le verdict
préserve également toute erreur de calibration.

## Reproduction

Lancer `python3 check.py` dans ce dossier. La récurrence propage des masses
entières. Les règles retenues sont contrôlées sur les 8 192 et 131 072 suites
complètes. Les unités de [stops.csv](stops.csv) et search.csv sont 10⁻ⁿ.
Dans summary.csv, p10 vaut dix fois la probabilité d'accord et k=0 désigne
l'absence de lecture supplémentaire. Lean ne certifie pas les CSV.

Le reçu utilise les sources du commit a9289a6 et Curtail.lean, hors travaux
concurrents. Pour le reproduire, suivre les [prérequis](../../evidence/lean-20261218/README.md)
dans une copie de cet instantané avec le nouveau fichier et exécuter le
script de vérification de ce répertoire de preuves.
