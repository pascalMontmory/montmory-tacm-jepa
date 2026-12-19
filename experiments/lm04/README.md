# LM-04 · Peut-on économiser un quart des cibles d'entraînement ?

**Décision du 19 décembre 2026.** Arrêt de cette allocation par rareté.
Sur les deux textes, le modèle à budget réduit dépasse en moyenne la
marge de perte admise. Les 16 diagnostics choisissent exactement trois
fenêtres dans chacun des quatre groupes. Une règle de décision permet
d'expliquer pourquoi.

## Résultat expérimental

[Protocole avant entraînement](protocol.md) · [Code](run.py) ·
[64 mesures brutes](raw.csv) · [Contrôles](check.py).

Même petit Transformer causal que [LM-03](../lm03/), huit graines par
texte et par méthode. Chaque cible est un caractère présenté au réseau,
répétitions comprises. La perte finale se lit en nats par caractère,
plus bas est meilleur. Les temps moyens en secondes incluent tri et pilote.

| Méthode | Cibles | Shakespeare | Fantine | Temps anglais | Temps français |
|---|---:|---:|---:|---:|---:|
| Uniforme 16 | 614 400 | 2,399961 | 2,311978 | 4,44 | 4,54 |
| Uniforme 12 | 460 800 | 2,431947 | 2,351226 | 3,66 | 3,70 |
| Trois par groupe | 460 800 | 2,432681 | 2,345601 | 3,72 | 3,82 |
| Quotas calculés | 460 800 | 2,431216 | 2,349822 | 3,88 | 3,94 |

Différences quotas moins témoin. Les bornes supérieures unilatérales
de Student utilisent huit différences appariées, avec correction de
Bonferroni sur les six comparaisons au risque familial de 5 %.

| Témoin | Écart anglais | Borne haute | Écart français | Borne haute | Seuil de la borne |
|---|---:|---:|---:|---:|---:|
| Uniforme 16 | +0,031255 | +0,048856 | +0,037844 | +0,056892 | < 0,010 |
| Uniforme 12 | −0,000732 | +0,008490 | −0,001404 | +0,012768 | < 0 |
| Trois par groupe | −0,001465 | +0,003770 | +0,004221 | +0,009339 | < 0 |

Aucun des six critères ne passe. Les 72 gradients individuels du pilote
coûtent six mises à jour de douze fenêtres. Comme les quotas restent égaux,
le bras calculé suit les mêmes 594 mises à jour que le bras à quotas fixes,
qui en effectue ensuite six de plus. Le léger écart entre ces deux bras
ne peut donc pas être crédité à une nouvelle répartition.

## Pourquoi les quotas restent égaux

Après 100 pas, le pilote estime pour chaque quartile de rareté la trace
Vᵢ de covariance du gradient individuel sur 18 fenêtres. Avec des tirages
indépendants à paramètres fixés et un poids égal pour chaque groupe,
la trace prévue pour le lot est la somme des Vᵢ/(16 nᵢ).
Le facteur 1/16 vient du carré du poids 1/4. Les quotas nᵢ sont entiers,
positifs et de somme 12.

À partir de trois fenêtres par groupe, retirer une fenêtre au groupe
de variance L coûte L/6 et en ajouter une au groupe de variance H
rapporte H/12, facteur commun 1/16 omis. Le gain est strict si et seulement
si H > 2L. Plus généralement, **si la variance maximale ne dépasse pas
deux fois la minimale, le partage égal est globalement optimal**.
La preuve donne un prix commun a/6 lorsque toutes les variances sont dans
[a, 2a]. Pour chaque groupe, ajouter ce prix par fenêtre rend le coût
minimal à trois fenêtres. La somme des prix est identique pour tout
partage admissible. À l'égalité, plusieurs optima sont possibles.

Les rapports maximum/minimum observés vont de 1,085 à 1,200 en anglais
et de 1,089 à 1,668 en français. Même avec des quotas fractionnaires,
la baisse moyenne de variance estimée face au partage égal ne dépasserait
que 0,067 % et 0,243 % respectivement. Ce calcul descriptif ajouté après
les essais utilise 1 − (Σ√Vᵢ)²/(4ΣVᵢ). Il concerne les estimations au pas
100, sans garantie sur les gradients ultérieurs ni sur la perte finale.

## Ce que vérifient Lean et Python

[Budget.lean](Budget.lean) importe
[PRNG.Allocation](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/Allocation.lean).
Les six résultats couvrent la borne continue appliquée aux quotas entiers,
la pondération, le coût du pilote, le certificat d'optimalité discret,
le cas du partage égal et le seuil strict de transfert. Les deux derniers
ont été ajoutés après observation des premiers quotas.
[Journal de compilation et axiomes](lean.log).

Python contrôle les 165 répartitions possibles, les poids et, pour chaque
allocation retenue, les 36 inégalités du certificat en arithmétique
rationnelle à partir des décimales du CSV. Lean ne certifie ni les gradients
PyTorch ni la précision statistique du pilote.

## Limites et reproduction

Le tri lit toute la partition d'entraînement. Le nombre de cibles vues
par le réseau ne mesure donc pas le volume de texte brut nécessaire.
Les temps CPU avec quatre processus simultanés sont indicatifs.
Les tests de LM-02 et LM-03 sont réutilisés. Deux livres et un petit
modèle ne suffisent pas à caractériser les grands modèles. Relecture
indépendante ouverte.

Depuis ce dossier, utiliser Python 3.11.2, les [dépendances](../../requirements.txt),
les [corpus de LM-02](../lm02/README.md#reproduction-depuis-ce-dossier),
Lean 4.8.0 et la révision de la bibliothèque liée ci-dessus avec Mathlib
compilée. Le script recompile le module importé dans un dossier temporaire.

```bash
bash verify.sh ../../../lean-verified-research/lean
python check.py raw.csv
bash replay.sh /tmp/tacm-lm01.txt /tmp/lm02-fr.txt > /tmp/lm04-replay.csv
python check.py /tmp/lm04-replay.csv
```
