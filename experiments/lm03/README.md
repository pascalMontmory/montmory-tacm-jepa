# LM-03 · La composition des lots améliore-t-elle le gradient ?

**Décision du 19 décembre 2026.** La stratification par rareté ne satisfait
pas le critère de poursuite. Après 200 pas, la trace estimée baisse en
moyenne de 3,17 % en anglais et 2,66 % en français. Après 600 pas,
l'écart estimé est de +0,59 % et −3,12 %. Ce sont des moyennes de rapports
par graine. On ne détecte pas de bénéfice final fiable sur les deux textes.

[48 entraînements](results/raw.csv) de 614 400 cibles chacun. Perte finale
en nats par caractère, huit graines par texte et par méthode.

| Tirage | Shakespeare | Fantine |
|---|---:|---:|
| Uniforme | 2,373086 | 2,310473 |
| Par position | 2,379953 | 2,313529 |
| Par rareté | 2,374118 | 2,307887 |

Écart rareté moins uniforme et IC apparié à 97,5 % par texte.

- Shakespeare +0,00103 [−0,01260 ; +0,01466], cinq gains sur huit.
- Fantine −0,00259 [−0,02053 ; +0,01536], quatre gains sur huit.

Préparation par rareté de 0,122 et 0,060 s, contre environ 0,002 s
en uniforme. Les entraînements durent en moyenne 4,57 à 4,78 s selon
les groupes, avec quatre processus CPU concurrents. Ces deux extraits
réutilisés et les graines ne représentent pas la diversité des langues.
Relecture indépendante ouverte.

## Théorème et portée

À paramètres fixes, g désigne une coordonnée du gradient d'une fenêtre.
On partage les fenêtres en B groupes de même taille. Pour B tirages
uniformes indépendants avec remise, la variance de la moyenne vaut
Var(g)/B. En prenant indépendamment une fenêtre dans chaque groupe,
la moyenne reste sans biais et sa variance vaut E[Var(g | groupe)]/B.
Le gain est donc Var(E[g | groupe])/B. En sommant sur les coordonnées,
on obtient le gain en trace de covariance. Un groupe peut avoir une
surprise très différente des autres mais le même gradient moyen.
Dans ce cas, le gain est nul.

[Stratified.lean](Stratified.lean) applique
[PRNG.ConditionalAveraging](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/ConditionalAveraging.lean)
pour vérifier la conservation de la moyenne et comparer les expressions
de variance divisées par B. Le passage des tirages indépendants à ces
expressions reste un argument sur papier. La preuve ne certifie ni le
générateur ni les trajectoires AdamW. [Journal Lean](lean.log).

## Mesure et contrôles

[Protocole](protocol.md) rédigé avant calcul, sans horodatage externe.
[Code](run.py) et [contrôles](check.py). Les 16 groupes ont le même
effectif. Le tri utilise la surprise moyenne des caractères cibles
calculée une fois sur l'entraînement. Les trois méthodes utilisent les
mêmes décalages aléatoires dans les groupes. Les fenêtres diffèrent.
La validation de LM-02 reste inutilisée.

[Mesures de bruit](results/noise.csv) sur les mêmes poids du témoin
uniforme, avec 64 gradients de lot par méthode et par point de mesure.
On somme les variances empiriques corrigées sur tous les paramètres
actifs avant AdamW. Une estimation finie peut dépasser le témoin même
si la variance théorique ne le dépasse pas. Les diagnostics sont exclus
du temps d'entraînement et ne modifient pas les poids.

## Reproduction

Utiliser Python 3.11.2, les [dépendances](../../requirements.txt), les
[deux corpus LM-02](../lm02/README.md#reproduction-depuis-ce-dossier)
et Lean 4.8.0. À partir de ce dossier, avec la bibliothèque et ses
dépendances Mathlib déjà compilées, choisir un répertoire de sortie neuf.

```bash
bash verify.sh ../../../lean-verified-research/lean
python check.py results
bash replay.sh /tmp/tacm-lm01.txt /tmp/lm02-fr.txt /tmp/lm03-replay
python check.py /tmp/lm03-replay
```
