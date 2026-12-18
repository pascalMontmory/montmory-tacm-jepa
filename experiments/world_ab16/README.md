# AB-16 · Premier petit JEPA temporel entraîné sur CPU

[Protocole](protocol.md) · [Correction](amendment.md) · [Modèle](run.py) · [Résultats](runs.csv) · [Moyennes](summary.csv) · [Différences appariées](paired.csv) · [Traces](steps.csv)

**English summary.** We trained a small joint embedding predictor on synthetic
sequences with ten paired seeds. Both temporal penalties reached 90.06%
on the delayed bit, with identical per-seed accuracy. The two-step contrast
reduced current A accuracy by 13.90 points versus SIGReg. The delayed gain
over SIGReg was inconclusive. This pilot does not establish a TACM advantage.

## Résultat principal

Chaque ligne résume dix entraînements de 300 pas. Une sonde linéaire ajustée
après entraînement lit la représentation H bruitée. A désigne le premier
bit courant du facteur persistant. B désigne le premier bit du facteur
à mémoire de deux pas. Le contrôle négatif est sa valeur à un pas.

| Variante | B à deux pas | A courant | B à un pas | MSE latente | Rang effectif H |
|---|---:|---:|---:|---:|---:|
| Prédiction seule | 60,57 % | 71,41 % | 49,80 % | 0,0000032 | 1,20 |
| SIGReg | 83,23 % | 99,06 % | 50,05 % | 0,1253 | 2,66 |
| SADL incluant SIGReg | 83,33 % | 99,11 % | 50,04 % | 0,1257 | 2,67 |
| SIGReg + C₁/2 | 90,06 % | 84,27 % | 49,87 % | 0,3677 | 2,43 |
| SIGReg + (C₁−C₂)/2 | 90,06 % | 85,16 % | 49,79 % | 0,3577 | 2,39 |

Le contraste gagne 6,84 points sur SIGReg pour B, IC descriptif à 95 %
[−1,10 ; +14,77]. Pour A, la différence vaut −13,90 points
[−25,07 ; −2,73]. Les deux pénalités temporelles ont les mêmes taux de
réussite sur B graine par graine. Aucune preuve d'un apport du terme C₂.
Le niveau théorique optimal de B en population est 90 %, avec fluctuations
d'échantillonnage sur les épisodes test. Ces intervalles de Student sur dix
graines sont exploratoires, sans correction de multiplicité.

La prédiction seule réduit l'écart-type global centré de Z à 0,00172
contre 0,785 avec SIGReg. La MSE brute dépend de cette échelle. Le rang
effectif est l'exponentielle de l'entropie des valeurs propres normalisées
de la covariance. Le pont SADL est actif à 65,4 % des pas. Les durées CPU
incluent sa reconstruction à chaque pas et n'établissent aucun avantage
matériel.

## Portée

Le même encodeur apprend les deux branches, sans enseignant mobile. Le
prédicteur ne reçoit que Z₀. Cⱼ est la corrélation globale des projections
centrées aux instants 0 et j. Le candidat exploite une troisième observation
et connaît le délai pertinent. Il s'agit d'un petit JEPA temporel, distinct
du protocole image de LeJEPA. SIGReg emploie la reproduction du dépôt
et SADL la classe amont épinglée. Aucun contrôle markovien dans ce pilote.
Les garanties AB-15 sur des accords binaires ne sont pas transférées.

## Reproduction

Depuis la racine dans l'environnement CPU de requirements.txt, dans une copie
si l'on souhaite préserver les mesures de temps originales, exécuter

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash fetch.sh
python experiments/world_ab16/check.py
python experiments/world_ab16/run.py
python experiments/world_ab16/analyze.py
```

Le dernier script seul vérifie les poids NPZ et les traces sauvegardées.
Il reconstitue la sonde principale par NumPy et QR avec les mêmes tirages
Torch, à une prédiction près sur 4096. Le test vérifie les chemins de
gradient, la dérivée de corrélation et le terme SIGReg commun. La revue
indépendante du premier passage a relevé le problème de centrage corrigé.
Les deux passages donnent des traces identiques à l’octet près et les mêmes
50 précisions principales. Les points de contrôle contiennent les paramètres
finaux, sans état Adam.
