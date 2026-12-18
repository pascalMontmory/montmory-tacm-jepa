# AB-18 · Contraintes par direction ou en moyenne ?

[Protocole](protocol.md) · [Données](runs.csv) · [Synthèse](summary.csv) · [Intervalles](paired.csv) · [Différences](differences.csv) · [Sondes](bits.csv)

**English summary.** Both two-lag losses recovered the current task bit
on every test episode, yielding 89.94% future accuracy. The four-bit
advantage of matching spectra over matching means came almost entirely
from one seed. Neither primary contrast passed the prespecified criterion.

## Douze graines, huit méthodes, 28 800 pas

Le critère principal est la moyenne des minima par graine des quatre
lectures linéaires de population sur H bruité. Les deux autres colonnes
sont des sondes empiriques réajustées sur 2048 épisodes, testées sur 4096.
Elles concernent A₁ courant et B₁ deux pas plus tard.

| Variante | Minimum moyen | A₁ | B₁ futur |
|---|---:|---:|---:|
| SIGReg | 77,11 % | 98,91 % | 78,28 % |
| SADL | 77,52 % | 98,90 % | 78,59 % |
| Mémoire AB-17 | 86,63 % | 92,19 % | 87,66 % |
| Isotropie | 83,57 % | 100 % | 81,58 % |
| Moyenne à un pas | 85,01 % | 100 % | 82,44 % |
| Spectre à un pas | 82,99 % | 100 % | 82,02 % |
| Moyennes aux deux délais | 97,18 % | 100 % | 89,94 % |
| Spectres aux deux délais | ≈ 100 % | 100 % | 89,94 % |

Les cinq dernières lignes incluent SIGReg et la pénalité d'isotropie.
Les deux dernières utilisent une observation de plus et connaissent les
persistances du monde. Le blanchiment ajoute 0,01 I. À covariance identité
il divise donc le spectre idéal par 1,01, alors que les cibles restent
celles du protocole sans cette atténuation.

**Résultat principal inconclusif.** Spectre moins moyenne à un pas,
−2,02 points, IC simultané [−10,28 ; +6,25]. Aux deux délais, +2,82
[−4,50 ; +10,14]. Sur la graine 181000, la lecture de B₂ tombe à 66,12 %
avec les moyennes. Cette graine explique presque tout l'écart. Le seuil
empirique de 90 % sur B₁ futur reste manqué. Les deux méthodes à deux
délais retrouvent pourtant le bit courant sur chaque exemple de test.
La réalisation du bruit donne alors 89,9394 % [sur ces lots](validation.csv).

## Limite de la projection

La revue indépendante a vérifié la formule de blanchiment et proposé
un [contre-exemple](rescale.py) distinct des entraînements. Multiplier la
coordonnée B₁ de H par ε puis la diviser par ε dans la projection laisse
Z inchangé. Avec bruit isotrope de 10 % de la dispersion globale sur H,
la précision sur le bit courant vaut Φ(ε/σ), soit 50,46 % à ε=0,001
[calcul](rescale.log). [Lean](../../mathematical_audit/learned/) vérifie
la compensation et un recouvrement sous bruit borné. Le calcul gaussien
reste numérique. Ce constat motive une supervision directement sur H.

## Reproduction

Depuis la racine, environnement CPU de requirements.txt, dans une copie.
Les poids NPZ permettent de sauter run.py. diagnose.py reprend l'intégration
des sondes de population d'AB-17. analyze.py contrôle les traces et les
sondes empiriques par QR, à un exemple près. check.py compare le spectre
à un problème généralisé SciPy, vérifie les rotations et les gradients.

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash fetch.sh
D=experiments/world_ab18
python "$D/check.py"
python "$D/run.py"
python "$D/diagnose.py"
python "$D/analyze.py"
python "$D/rescale.py"
```
