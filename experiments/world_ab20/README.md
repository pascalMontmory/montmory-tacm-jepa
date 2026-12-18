# AB-20 · Sélection active sur des contextes inédits

[Protocole](protocol.md) · [72 entraînements](runs.csv) · [Moyennes](summary.csv) · [Contrastes](paired.csv) · [Acquisitions](selection.csv) · [Par vague](trajectory.csv)

**English summary.** We held out half of 1024 nuisance contexts and scored
the direct head on all 8192 unseen inputs. With 64 labels, uncertainty
sampling and ordinary auxiliary supervision reached 85.58% expected
accuracy. The conditional Anchor loss reached 83.38% with its own active
policy. The benefit of uncertainty sampling over random sampling remains
inconclusive. This synthetic test keeps the task bit visible at the input.

## Résultat préspécifié

Précision future attendue de la tête directe, sans sonde supplémentaire,
sur les 8192 entrées réservées. Moyennes sur 12 graines. La tête apprend
avec 16 nouvelles étiquettes par vague. Chaque vague ajoute aussi 75 pas
d'optimisation, donc les colonnes ne séparent pas le temps du budget.

| Acquisition et perte | 16 | 32 | 48 | 64 |
|---|---:|---:|---:|---:|
| Uniforme, simple | 58,50 % | 64,33 % | 76,24 % | 82,60 % |
| Uniforme, Anchor | 58,44 % | 63,56 % | 73,71 % | 78,80 % |
| Incertitude, simple | 58,50 % | 66,79 % | 77,87 % | 85,58 % |
| Incertitude, Anchor | 58,44 % | 66,46 % | 76,00 % | 83,38 % |

Sur la dernière colonne, intervalles de Student appariés à 95 % avec
correction de Bonferroni pour quatre contrastes. Les bornes restent
approximatives sur douze graines.

| Écart en points | Moyenne | IC simultané |
|---|---:|---:|
| Actif − uniforme, simple | +2,98 | [−2,06 ; +8,02] |
| Actif − uniforme, Anchor | +4,58 | [−2,10 ; +11,27] |
| Anchor − simple, uniforme | −3,80 | [−7,69 ; +0,09] |
| Anchor − simple, actif | −2,20 | [−4,12 ; −0,27] |

Aucune borne basse positive. Le dernier contraste est défavorable à la
politique Anchor active dans ce pilote. Il inclut ses choix d'exemples,
car les logits dépendent de la perte. Les deux politiques interrogent 64
cibles chacune, sur un total de 1024 candidats examinés. L'activation
d'Anchor vaut 75,81 % sous tirage uniforme et 76,50 % sous sélection active.

## Lecture des quatre bits

Les sondes supplémentaires utilisent les états propres de toute la moitié
d'apprentissage après gel. Elles évaluent les bits courants sur H bruité.
Leur accès aux bits propres interdit de les assimiler aux têtes directes.
Les modèles sans tête SIGReg et SADL sont évalués uniquement ici.

| Méthode | A₁ | A₂ | B₁ | B₂ |
|---|---:|---:|---:|---:|
| SIGReg | 96,86 % | 97,10 % | 62,84 % | 64,58 % |
| SADL | 96,87 % | 97,11 % | 62,86 % | 64,58 % |
| Simple active | 95,12 % | 95,82 % | 97,95 % | 60,42 % |
| Anchor active | 95,14 % | 95,87 % | 96,66 % | 60,60 % |

La supervision ciblée favorise la lecture de B₁. La lecture de B₂ reste
faible. Le monde conserve la même règle et B₁ est directement visible
dans l'entrée. Le transfert porte uniquement sur les combinaisons de
nuisances. Les contextes réservés changent avec la graine et restent
exclus des lots, des acquisitions et des ajustements. Les mesures de
trajectoire ne pilotent ni les décisions ni le choix du modèle final.

## Vérification et portée de Lean

[Transfer.lean](Transfer.lean) vérifie que, pour neuf continuations sans
inversion et une avec inversion par état, la moyenne des crédits vaut
0,1 + 0,8 fois la fraction de bits corrects. Le contraste entre deux têtes
vaut donc 0,8 fois la différence des nombres de succès divisée par la
taille du domaine. Les [trois déclarations](lean.log) concernent le modèle
fini. L'entraînement, les marges et les intervalles sont vérifiés en Python.

La revue indépendante a vérifié les 47 premières vagues disponibles.
analyze.py régénère le découpage et vérifie les 49 152 scores candidats
pour la sélection (classement des logits enregistrés), les 3072 étiquettes
cumulées sur les 48 entraînements supervisés et les 21 600 pertes. Il
recalcule les scores finaux avec NumPy depuis les poids, à une décision
près sur le domaine. Les coûts incluent la journalisation des acquisitions
et excluent les évaluations intermédiaires et la sauvegarde des poids.

## Rejeu exploratoire après observation

[Décision](replay.md) · [Programme](replay.py) · [Résultats](replay.csv)

Chaque suite d'acquisition active est figée et rejouée avec les deux
pertes sans interroger d'autre cible. Les 24 répétitions de la perte
d'origine restituent exactement tous les poids sauvegardés. Les 24
entraînements croisés donnent les comparaisons suivantes.

| Source des exemples | Simple | Anchor | Anchor − simple |
|---|---:|---:|---:|
| Simple active | 85,58 % | 83,73 % | −1,85 point |
| Anchor active | 85,68 % | 83,38 % | −2,30 points |

À suite fixée, Anchor est en retrait sur 10 graines sur 12 pour chaque
source. Cela suggère que le seuil mérite d'être remis en cause avant
le mécanisme de sélection. Les suites sont elles-mêmes issues de modèles
entraînés sur ces graines. Le rejeu ne constitue pas une confirmation
indépendante. Une suite figée ne simule pas les choix qu'aurait faits
le second modèle en ligne.

## Reproduction

Dans une copie du dépôt avec les versions CPU de requirements.txt,
lancer depuis la racine. Les fichiers fournis permettent de sauter
run.py. Le rejeu suppose pool.csv et les poids actifs d'origine.
Pour Lean 4.8.0, définir LEAN_PROJECT comme dans les
[prérequis](../../evidence/lean-20261218/README.md).

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash fetch.sh
D=experiments/world_ab20
python "$D/run.py"
python "$D/analyze.py"
python "$D/replay.py"
bash "$D/lean.sh"
```
