# AB-22 · Quelle observation acquérir, et quand ?

[Protocole](protocol.md) · [Moyennes](summary.csv) · [Mesures](audit.csv) · [Contrastes](paired.csv) · [Écarts par graine](differences.csv) · [Décisions](decisions.csv)

**English summary.** With identical randomly chosen labels, spacing four
batches instead of acquiring all labels upfront improved mean accuracy by
1.29 points. Under uncertainty sampling, the difference was 7.53 points,
including the effect of using an untrained head for upfront acquisition.
The interaction interval includes zero. We did not establish a benefit
from either controller's memory.

## Deux décisions sur le même budget

Sur douze graines, chaque politique obtient 64 cibles en quatre blocs de
16. La tête auxiliaire simple prédit B₁ deux pas plus tard. Test sur
8192 entrées réservées par graine, sans réajustement de la tête, bruit
intégré comme dans [AB-20](../world_ab20/). Le bras uniforme reçoit
exactement les mêmes exemples avec les mêmes cibles entre calendriers.
Le bras actif retient les plus faibles marges absolues après une première
vague uniforme. Ses exemples changent lorsque les dates changent.

| Calendrier | Sélection uniforme | Sélection active |
|---|---:|---:|
| Tout dès le début | 85,02 % | 80,37 % |
| Pas 0, 75, 150, 225 | 86,31 % | 87,90 % |
| Un examen favorable | 86,92 % | 86,95 % |
| Deux examens consécutifs | 85,24 % | 88,86 % |
| Dates des deux examens reprises d'une autre graine | 85,21 % | 87,98 % |

Un examen favorable signifie que l'entropie croisée sur les exemples
déjà acquis est au plus 0,50 nat. Le contrôleur à mémoire retient si
l'examen précédent était favorable depuis le dernier achat. Les échéances
forcent les achats nécessaires. L'état de contrôle évolue avec les observations
du réseau. Aucune hypothèse de stationnarité ou d'optimalité.

## Résultats principaux

IC de Student simultanés à 95 % avec Bonferroni sur quatre écarts
appariés. Les intervalles restent approximatifs sur douze graines.

| Écart en points | Moyenne | Intervalle | Gains sur 12 |
|---|---:|---:|---:|
| Vagues régulières − tout dès le début, uniforme | +1,29 | [−4,04 ; +6,63] | 6 |
| Actif − uniforme, vagues régulières | +1,59 | [−1,26 ; +4,43] | 9 |
| Deux examens − un, uniforme | −1,68 | [−6,50 ; +3,14] | 4 |
| Interaction sélection × calendrier | +6,24 | [−0,10 ; +12,57] | 10 |

Aucun contraste ne satisfait le critère annoncé. Le passage aux vagues
régulières gagne 7,53 points dans le bras actif. Au départ, le classement
actif s'appuie sur les marges d'une tête aléatoire. Les dates changent donc
la pertinence des acquisitions. Une partie du gain peut venir d'un mauvais
départ du comparateur. La différence des gains entre sélections est
l'interaction de la dernière ligne. Elle ne mesure pas un gain de mémoire.

La meilleure moyenne observée, 88,86 %, dépasse le rejeu de 0,88 point.
Le décalage circulaire conserve la distribution des dates et crée des
dépendances entre graines. Ce contrôle reste descriptif. Le délai des
achats modifie aussi les répétitions, les gradients et l'état d'Adam.

## Deuxième mémoire et coût

[Extension après observation partielle](extension.md) · [Résultats](extra_comparison.csv).
Sur 24 entraînements supplémentaires, une moyenne exponentielle des marges
par candidat tous les 15 pas donne 87,94 % sous dates régulières (+0,04 point)
et 88,16 % avec la règle des deux examens (−0,70 point). La deuxième
comparaison inclut les réactions du calendrier. L'observation répétée des
candidats demande du calcul. Pas de justification empirique ici pour
combiner les deux mémoires.

[Budget.lean](Budget.lean) vérifie que la règle d'échéance garantit les
64 acquisitions pour toute suite de huit demandes binaires. Il vérifie
aussi le décompte des expositions cumulées, 19 200 pour le lot initial,
12 000 pour quatre vagues régulières. La moyenne de la perte auxiliaire
est normalisée à chaque pas. Compter les expositions ne mesure ni la durée
totale ni l'information indépendante. Les quatre preuves ne portent pas
sur la précision des réseaux.

## Reproduction

Dans une copie, environnement CPU du dépôt, réglage LEAN_PROJECT comme en
[AB-20](../world_ab20/). Avec les poids et journaux fournis, seules
l'analyse et la vérification Lean sont nécessaires. La revue indépendante
initiale porte sur les treize premières banques complètes. Le script
vérifie les 36 000 pertes principales, les décisions enregistrées, les
identités des exemples uniformes, la provenance des étiquettes et les
têtes finales par NumPy à une décision près. Il contrôle aussi les 7200
pertes et les classements lissés de l'extension. Les marges instantanées
du pilote principal ne sont pas archivées à chaque acquisition. Leur
classement complet demande de rejouer l'entraînement.

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash fetch.sh
D=experiments/world_ab22
python "$D/run.py"
python "$D/persistent.py"
python "$D/analyze.py"
bash "$D/lean.sh"
```
