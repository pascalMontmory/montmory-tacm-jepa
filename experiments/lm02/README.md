# LM-02 · Quel poids donner aux fréquences locales ?

**19 décembre 2026. Décision.** Le critère du [protocole](protocol.md)
échoue. Le calcul du poids avant entraînement dégrade le résultat anglais
face au poids fixe. La combinaison après entraînement mérite un essai
indépendant. Les textes, le modèle et les graines limitent la portée du résultat.

## De la bibliothèque au code

[CertifiedControl.lean](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/CertifiedControl.lean)
fournit les identités `mse_expansion` et `robust_weight_optimal`.
[Weight.lean](Weight.lean) les importe et prouve, pour une loi finie,
que l'excès de risque quadratique au poids b vaut V(b−C/V)²,
où C = E[fz] et V = E[z²] > 0. [Compilation](lean.log) avec les quatre
modules sources. Le message du linter concerne la commande d'audit
`#print axioms`. Aucune hypothèse de centrage de z ni de préservation
de moyenne n'est nécessaire pour cette identité.

Sur une position et une lettre tirées uniformément, y indique la vraie
lettre, u est uniforme et q donne les fréquences après deux caractères.
Poser f = u−y et z = u−q. Alors f−bz est l'erreur du mélange. La constante
de normalisation disparaît dans C/V. [run.py](run.py) calcule les sommes
par histogrammes, borne b pour éviter log(0) et prévoit zéro si V est nul.
Le réseau apprend à corriger le logarithme du mélange par addition de
ses propres scores. Cette architecture a une antériorité dans
[N-gram Is Back, v3, p. 3](https://arxiv.org/pdf/2210.14431#page=3).

La preuve porte sur la table avant correction neuronale et sur les données
de calibration. Elle ne garantit ni la perte logarithmique du réseau,
ni sa vitesse de convergence, ni la généralisation. La bibliothèque
formalise ici un calcul classique. Le résultat serait identique avec la
même formule implémentée sans Lean.

## Expérience principale

[64 entraînements](raw.csv). Perte moyenne en nats par caractère, plus bas
est meilleur. Tests de 111 488 cibles anglaises et 65 792 françaises.
Chaque cellule agrège huit initialisations et tirages de lots appariés.

| Méthode | Shakespeare | Fantine |
|---|---:|---:|
| Transformer seul | 2,457304 | 2,382199 |
| Réseau et table, poids 0,9 | 2,170238 | 1,933569 |
| Réseau et table, poids calculé | 2,190730 | 1,931608 |
| Table avec repli seule | 2,174193 | 1,958627 |
| Réseau et table avec repli | 2,148737 | 1,924361 |

Poids moyens 0,94993 et 0,99179. Différences calculé moins fixe, IC
appariés à 97,5 % par texte, correction de Bonferroni pour deux textes.

- Shakespeare +0,02049 [0,01860 ; 0,02238].
- Fantine −0,00196 [−0,00355 ; −0,00037].

Le repli ajoute dix observations fictives distribuées selon le caractère
précédent (bigrammes lissés par ajout de un). Entraîner avec ce repli bat
la table seule dans les 16 paires. Chaque table lit au préalable les
403 200 trigrammes des fenêtres d'entraînement et reste nécessaire en
inférence. Pour 400 mises à jour, temps indicatifs réseau seul 3,01/3,06 s,
avec repli 3,19/3,27 s, plus environ 0,01 s de préparation. Processus
concurrents. Les mesures ne démontrent aucune économie de calcul.

## Contrôle exploratoire ajouté après les premiers résultats

[16 rejeux](posthoc.csv) du réseau seul. [posthoc.py](posthoc.py) remplace
u par les probabilités du réseau déjà entraîné et q par la table avec repli.
Le poids de la table est borné à [0,1]. Le mélange porte directement sur
les probabilités. La calibration utilise seulement le dixième réservé,
y compris pour la grille de 101 poids minimisant la perte logarithmique.

| Mélange après entraînement | Shakespeare | Fantine |
|---|---:|---:|
| Moitié chacun | 2,190602 | 2,055421 |
| Formule quadratique | 2,141948 | 1,955130 |
| Grille logarithmique | 2,144260 | 1,953694 |

La formule attribue en moyenne 91,2 % et 98,4 % à la table. Elle bat
la table seule dans les 16 cas, mais le gain français moyen n'est que
de 0,00350 nat. Elle gagne contre la grille huit fois sur huit en anglais
et zéro fois en français. Aucune supériorité générale établie.
Le contrôle change aussi le mode de combinaison, ce qui empêche d'isoler
l'effet du moment d'introduction de la table.

## Reproduction depuis ce dossier

Python 3.11.2, [dépendances](../../requirements.txt), Lean 4.8.0 dans
le PATH. Utiliser la révision liée ci-dessus avec ses dépendances Mathlib
compilées. Les deux fichiers téléchargés sont vérifiés par SHA-256.
Le script retire l'enveloppe Gutenberg et construit le vocabulaire sur
l'entraînement avec une classe inconnue. Les découpages diffèrent de LM-01.

```bash
bash verify.sh ../../../lean-verified-research/lean
curl -fsSL https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt -o /tmp/tacm-lm01.txt
curl -fsSL https://www.gutenberg.org/cache/epub/17489/pg17489.txt -o /tmp/lm02-fr.txt
bash replay.sh /tmp/tacm-lm01.txt /tmp/lm02-fr.txt > /tmp/lm02-main.csv
bash posthoc.sh /tmp/tacm-lm01.txt /tmp/lm02-fr.txt > /tmp/lm02-post.csv
python check.py /tmp/lm02-main.csv /tmp/lm02-post.csv
python check.py raw.csv posthoc.csv
```

[Contrôles](check.py) par dénombrement direct, identité numérique,
normalisation, causalité et concordance des deux extrémités du mélange
avec les essais principaux à 2×10⁻⁶ près. Relecture indépendante ouverte.

Prochaine obligation proposée, fixer sur de nouveaux textes un protocole
avec le même mélange de probabilités pendant et après apprentissage,
des modèles plus entraînés, une référence par grille et un budget en
secondes incluant la construction de la table. Vérifier si le gain survit
quand le réseau seul dépasse déjà la table.
