# LM-05 · Peut-on écarter des fenêtres redondantes avant le calcul du gradient ?

**Décision du 19 décembre 2026.** Arrêt de l'appariement par fréquence
des caractères. La réduction de 16 à 12 fenêtres économise un quart des
cibles présentées au Transformer. Sur les deux livres la perte augmente
au-delà de la marge choisie. Le tirage direct de douze fenêtres obtient
une meilleure précision de gradient en moyenne.

## Expérience principale

[Protocole avant entraînement](protocol.md) · [Code](run.py) ·
[64 mesures brutes](results/raw.csv) · [Contrôles](check.py).

Le même Transformer causal que dans [LM-04](../lm04/) reçoit 600 lots.
Chaque fenêtre contient 64 cibles. Le témoin complet en traite 614 400,
les trois autres méthodes 460 800. Le sélecteur examine les 16 fenêtres
candidates et choisit les deux histogrammes de caractères les plus proches,
les retire, puis répète cette opération trois fois. Un tirage équiprobable
indépendant désigne le membre de chaque paire qui sera présenté au réseau
avec un poids double. Les huit autres fenêtres gardent leur poids initial.
Aucune passe du réseau n'intervient dans cette sélection.

Perte finale moyenne en nats par caractère, huit graines par texte.
Les durées en secondes incluent la sélection et excluent les diagnostics.

| Tirage | Shakespeare | Fantine | Temps anglais | Temps français |
|---|---:|---:|---:|---:|
| Lot complet de 16 | 2,400162 | 2,307881 | 4,39 | 4,63 |
| Douze premières fenêtres | 2,432381 | 2,348882 | 3,77 | 3,75 |
| Quatre paires aléatoires | 2,439658 | 2,360946 | 3,67 | 3,82 |
| Quatre paires par histogrammes | 2,431947 | 2,356675 | 3,78 | 3,82 |

Écarts histogrammes moins témoin. Bornes supérieures unilatérales de
Student sur huit différences appariées, risque familial de 5 % corrigé
par Bonferroni pour quatre contrastes. Aucune borne ne passe son seuil.

| Témoin | Écart anglais | Borne haute | Écart français | Borne haute | Seuil |
|---|---:|---:|---:|---:|---:|
| Lot complet | +0,03179 | +0,04354 | +0,04879 | +0,06552 | < 0,010 |
| Douze premières | −0,00043 | +0,00594 | +0,00779 | +0,01402 | < 0 |

La sélection par histogrammes prend en moyenne 7,9 et 5,5 millisecondes
pour les 600 lots préparés ensemble. Les temps CPU avec quatre processus
concurrents sont indicatifs. Le corpus brut requis reste inchangé.

## Calcul du bruit ajouté

À poids fixes, gᵢ est le gradient de la fenêtre i, S la somme des distances
au carré à leur moyenne, et P la somme des distances au carré entre les
membres des quatre paires. Pour chaque paire, le tirage ajoute au gradient
moyen la différence des deux gradients divisée par 16, avec un signe
aléatoire. Cette erreur est centrée. Les termes croisés disparaissent en
espérance par indépendance des signes.

- L'erreur quadratique moyenne conditionnelle de l'appariement vaut P/256.
- Celle d'un sous-ensemble uniforme de douze fenêtres vaut S/720. Les
  probabilités d'inclusion simple et double sont 12/16 et (12×11)/(16×15).
  À lot non ordonné fixé, les douze premières fenêtres d'un tirage
  échangeable réalisent cette loi.
- L'appariement gagne exactement quand **45 P < 16 S**.

[Les cinq résultats Lean](Pair.lean) utilisent
[PRNG.FiniteLaw](https://github.com/pascalMontmory/lean-verified-research/blob/1844b10f220ad912d001673efd73a9266e4d6424/lean/PRNG/FiniteLaw.lean).
Ils vérifient l'erreur d'une paire, son agrégation sous hypothèses de
centrage et d'orthogonalité, le seuil, le calcul algébrique du sous-ensemble
à partir des coefficients d'inclusion et un contre-exemple scalaire avec
gradients opposés. Les probabilités d'inclusion, la réalisation par le
générateur et le passage aux gradients PyTorch sont extérieurs aux preuves.
Le contre-exemple ne prétend pas construire un Transformer réalisant ces
gradients. [Journal et axiomes](lean.log).

## Un meilleur choix des paires suffirait-il ?

[Diagnostics sur 192 lots](results/gradient.csv), 12 par modèle complet
aux poids finaux, sur des fenêtres d'entraînement. Le tableau rapporte
le rapport des erreurs quadratiques moyennes à celle du sous-ensemble
uniforme. Une valeur inférieure à 1 est favorable. Les gains comptent les
lots où l'erreur conditionnelle est strictement plus basse.

| Choix des paires | Shakespeare | Gains sur 96 | Fantine | Gains sur 96 |
|---|---:|---:|---:|---:|
| Aléatoire | 1,5410 | 0 | 1,4854 | 0 |
| Histogrammes | 1,2793 | 4 | 1,2215 | 5 |
| Glouton sur gradients connus | 0,9997 | 36 | 1,0179 | 24 |
| Minimum sur gradients connus | 0,9927 | 39 | 1,0129 | 27 |

Le contrôle positif remplace les quatre dernières fenêtres par des copies
des quatre premières. Les histogrammes donnent alors une erreur nulle
dans les 192 cas. Deux textes différents peuvent néanmoins avoir le même
histogramme. Sur les lots initiaux, le gain apparaît dans 9 cas sur 192.

La dernière ligne est une analyse exploratoire ajoutée après les premiers
résultats. Les [16 rejeux du témoin complet](optimum.py) fournissent les
[120 distances au carré par lot](results/distances.csv). Le
[calcul par programmation dynamique](optimal_check.py) considère chaque
sous-ensemble de huit candidats. Il associe le premier sommet à chacun
des sept autres, ajoute le coût minimal pour les six sommets restants
et conserve le minimum, en réutilisant les solutions des sous-ensembles
plus petits. Le calcul utilise les distances enregistrées en double précision.
Les distances permettent aussi de retrouver S et le coût des paires aléatoires.

**Dans 126 lots sur 192, aucun choix de quatre paires disjointes ne bat
le tirage uniforme de douze fenêtres** avec ces poids et ces tirages de
représentants indépendants. Les gradients complets sont nécessaires à ce
diagnostic. Il ne prédit pas l'effet d'une autre politique aux étapes
antérieures de l'apprentissage. Les lots d'une même graine partagent les
mêmes paramètres. Ces deux textes réutilisés et ce modèle miniature ne
permettent pas de généraliser aux grands modèles.

## Reproduction

Depuis ce dossier, utiliser Python 3.11.2, les [dépendances](../../requirements.txt),
les [corpus de LM-02](../lm02/README.md#reproduction-depuis-ce-dossier),
Lean 4.8.0 et la bibliothèque à la révision liée plus haut avec Mathlib
compilée. Choisir un répertoire de sortie neuf.

```bash
bash verify.sh ../../../lean-verified-research/lean
python check.py results
python optimal_check.py results
bash replay.sh /tmp/tacm-lm01.txt /tmp/lm02-fr.txt /tmp/lm05-replay
bash optimum.sh /tmp/tacm-lm01.txt /tmp/lm02-fr.txt > /tmp/lm05-replay/distances.csv
python check.py /tmp/lm05-replay
python optimal_check.py /tmp/lm05-replay
```

Le contrôle Python énumère aussi les 16 choix des représentants et les
1 820 sous-ensembles de taille douze sur un lot synthétique. Relecture
indépendante ouverte.
