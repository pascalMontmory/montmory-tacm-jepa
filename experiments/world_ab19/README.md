# AB-19 · TACM-Anchor pendant l'apprentissage

[Protocole](protocol.md) · [Banques](banks.csv) · [84 entraînements](runs.csv) · [Synthèse](summary.csv) · [Intervalles](paired.csv) · [Vérifications](validation.csv)

**English summary.** With 64 labeled episodes, both the conditional loss
and plain auxiliary supervision met the two sample-mean goals. No advantage
of gating was established. With 16 labels, the conditional head alone scored
83.32%, compared with 89.92% for a new probe trained on 2048 additional
episodes. This finite world contains only 16 input states.

## Ce que paient les étiquettes

Le petit JEPA apprend avec une banque fixe supplémentaire de 16 ou 64
épisodes étiquetés. La tête auxiliaire lit H. Elle est entraînée sur les
mêmes exemples à chaque pas. La variante simple minimise l'entropie
croisée L, Anchor v0 pénalise seulement son excès au-dessus de l'entropie
du bruit connu. Les deux termes ont le même coefficient 0,25. Ce pilote
est semi-supervisé. Aucun avantage de coût mural n'est présumé.

**Tête directe** désigne la décision de cette tête sur H propre, sans
ajustement supplémentaire. Les colonnes A et B utilisent les sondes
bruitées d'AB-17 avec 2048 épisodes d'ajustement supplémentaires, communs
à toutes les méthodes. Les scores moyens portent sur douze graines.

| Variante | A₁ | B₁ futur | Tête directe B₁ futur | Pénalité active |
|---|---:|---:|---:|---:|
| SIGReg | 100 % | 81,18 % | — | — |
| SADL | 100 % | 81,21 % | — | — |
| Simple 16 | 99,35 % | 89,92 % | 83,76 % | 100 % |
| Anchor 16 | 99,24 % | 89,92 % | 83,32 % | 66,33 % |
| Simple 64 | 99,04 % | 90,03 % | 90,03 % | 100 % |
| Anchor 64 | 99,03 % | 90,03 % | 90,03 % | 80,36 % |
| Anchor 64, cibles permutées | ≈ 100 % | 83,78 % | 49,92 % | 100 % |

Les deux variantes à 64 vraies cibles franchissent les seuils moyens de
98 % et 90 %. Le bruit fini explique le dépassement du plafond théorique
de 90 %. Les banques couvrent en moyenne 10,75 puis 15,92 des 16 états.
De nouveaux épisodes peuvent donc présenter les mêmes entrées. Aucun
résultat sur une grande variété d'états ou sur images n'en découle.

**La condition d'activation n'a pas établi d'avantage.** Les taux B de
la sonde sont identiques graine par graine entre simple et Anchor à chaque
budget. Les intervalles dégénérés sur ces écarts ne prouvent pas une
égalité en population. Face à SIGReg, Anchor 64 gagne 8,84 points sur B,
IC simultané [−6,06 ; +23,74]. Sur A, −0,97 [−3,31 ; +1,38].
Aucun des contrastes ne satisfait le critère statistique conjoint.
Ces intervalles de Student sont approximatifs sur douze graines.

## Pourquoi le seuil ne certifie pas la lecture

[Preuve Lean](../../mathematical_audit/learned/) et [test PyTorch](check.py).
Si le modèle attribue à la bonne classe une probabilité de 0,49 sur 6
exemples sur 16 et 0,99 sur les autres, la perte moyenne vaut environ
0,27379, sous le seuil 0,32508. La pénalité est nulle malgré 37,5 %
d'erreurs. Même construction pour 24 sur 64. C'est un contre-exemple
construit, distinct des taux observés. AB-15 porte sur une décision
binaire à horizon fixe. Il ne justifie pas cet arrêt du gradient sur une
banque réutilisée par un réseau en cours d'apprentissage.

## Reproduction

Même environnement CPU que pour AB-18, dans une copie. Les poids sauvés
permettent de sauter run.py. La revue indépendante initiale couvre 9600 pas.
analyze.py contrôle les 25 200 pertes, le déclenchement et les sondes par
QR ainsi que les têtes directes depuis les poids (tolérance d'un exemple).
diagnose.py calcule les quatre lectures de population, analyse secondaire.

```bash
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash fetch.sh
D=experiments/world_ab19
python "$D/check.py"
python "$D/run.py"
python "$D/diagnose.py"
python "$D/analyze.py"
```
