# AB-17 · Une corrélation globale suffit-elle pour préserver A et B ?

[Protocole préalable](protocol.md) · [Entraînement](run.py) · [96 mesures](runs.csv) · [Moyennes](summary.csv) · [Écarts appariés](paired.csv) · [28 800 pas](steps.csv)

**English summary.** None of eight methods met both mean accuracy targets
(98% on current A₁ and 90% on future B₁). Exponential smoothing improved
both sample means versus instantaneous feedback, but simultaneous intervals
included zero. A global lag correlation can hide large differences between
individual bits. Results concern this synthetic mini-JEPA and linear probes.

## Résultat sur douze graines communes

Les sondes linéaires lisent la sortie H bruitée de l'encodeur gelé du
[petit JEPA AB-16](../world_ab16/README.md). Les graines sont nouvelles.
La lecture de B₁ futur porte sur t+2, celle de A₁ sur t. Les colonnes
indiquent les moyennes des douze entraînements par méthode.

| Méthode | A₁ courant | B₁ futur | MSE latente | C₁ final |
|---|---:|---:|---:|---:|
| SIGReg | 98,64 % | 79,87 % | 0,107 | 0,847 |
| SADL incluant SIGReg | 98,64 % | 80,16 % | 0,108 | 0,847 |
| SIGReg + 0,15 C₁ | 89,86 % | 88,05 % | 0,210 | 0,668 |
| SIGReg + 0,25 C₁ | 86,48 % | 88,89 % | 0,282 | 0,480 |
| SIGReg + 0,35 C₁ | 83,45 % | 90,06 % | 0,346 | 0,250 |
| SIGReg + 0,50 C₁ | 82,21 % | 90,06 % | 0,374 | 0,039 |
| SIGReg + contrôle réactif | 96,65 % | 81,08 % | 0,250 | 0,601 |
| SIGReg + mémoire exponentielle | 97,31 % | 83,45 % | 0,259 | 0,589 |

**Objectif conjoint manqué.** La mémoire gagne en moyenne 2,37 points
sur B₁ face au réactif, IC simultané à 95 % [−6,32 ; +11,06], et 0,67
sur A₁ [−12,62 ; +13,95]. Le critère de supériorité prédéfini échoue.
Les intervalles de Student avec correction de Bonferroni sur 14 écarts
restent approximatifs sur douze graines, avec effets de plafond et valeurs
extrêmes. Aucun résultat de confirmation. Le poids moyen de la mémoire
est 0,254 contre 0,302 pour le réactif. On compare donc les politiques
complètes, sans isoler le seul effet de la mémoire à poids moyen égal.

Le contrôle négatif à t+1 reste entre 50,45 % et 50,60 % (arrondi).
Les poids 0,35 et 0,50 restituent B₁ courant sur chaque observation test
avec la sonde future. La réalisation du bruit donne alors 90,0594 %,
pour une précision théorique de 90 %. Les autres méthodes restent en
dessous même en intégrant ce bruit [à partir de la fidélité](validation.csv).

## Ce que le contrôleur mesure

C₁ est le cosinus des matrices Z centrées à deux instants consécutifs.
Le repère 0,49 suppose que les deux facteurs sont également représentés.
Le contrôle réactif est équivalent pour le gradient à une pénalité scalaire
fixe. Si v = 0,25 + 1,5(C₁ − 0,49), alors la dérivée par rapport à C₁ de
(max(v,0)² − max(v−0,5,0)²)/3 vaut clip(v,0,0,5). Le code applique ce
poids détaché à C₁. La valeur de la perte enregistrée diffère de cette
primitive. La moyenne exponentielle introduit un état dépendant du passé.

**Diagnostic exploratoire ajouté après observation partielle.**
Sur la graine 171010 du contrôle réactif, une sonde linéaire de population
atteint 50,02 % sur B₁ courant et 99,99 % sur B₂ courant. Sur les graines
171006 et 171008 avec mémoire, C₁ vaut 0,608 et 0,603, mais la lecture
linéaire de B₁ courant vaut respectivement 71,63 % et 99,99 %.
Ce constat concerne une sonde donnée. Il ne prouve aucune perte irréversible
d'information. Une piste à tester est de contrôler séparément plusieurs
directions du latent puis de vérifier les quatre bits hors entraînement.

[Calcul sur les 16 états](diagnose.py) · [Scores par bit](bits.csv).
Les sondes supplémentaires visent les bits courants propres. Avec H centré,
le coefficient de moindres carrés est donné par
(HᵀH/16 + σ²I)⁻¹ HᵀX/16, où σ est 10 % de la dispersion globale avec
le même plancher qu'AB-16. On intègre le bruit gaussien par sa fonction
de répartition sur chaque marge. Ces scores diffèrent du critère principal
qui utilise des sondes ajustées sur échantillons.

## Reproduction et portée

Utiliser l'environnement CPU du dépôt depuis sa racine dans une copie.
Les poids NPZ finaux permettent de lancer uniquement les contrôles et les
analyses. Le temps par méthode inclut la reconstruction de SADL à chaque pas.
Les zéros des colonnes state et observed pour SIGReg et SADL indiquent
un contrôle absent. Les poids fixes consignent C₁ dans state par convention.

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash fetch.sh
python experiments/world_ab17/run.py
python experiments/world_ab17/check.py
python experiments/world_ab17/analyze.py
python experiments/world_ab17/diagnose.py
```

[Contrôles des gradients](check.py) et [relecture](analyze.py).
La revue indépendante initiale couvre les 5 100 premiers pas. Le script
vérifie les 28 800 pertes et mises à jour du contrôleur et recalcule les
deux lectures principales depuis les poids avec NumPy et QR (tolérance
d'une prédiction sur 4096, tirages Torch partagés). Aucun résultat de
cette campagne n'est certifié en Lean ou extrapolé aux images.
