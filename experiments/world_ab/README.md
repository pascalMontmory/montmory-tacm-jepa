# Monde AB · Prédire demain ou garder l'information pour après-demain ?

**Conclusion.** La prédiction latente à un pas favorise E1. E3 reste plus utile
à deux pas. Le classement avec SIGReg dépend du codage. Une statistique passive
ne peut pas identifier en général la perte du facteur utile. Un diagnostic
conditionné par la tâche fonctionne dans ce monde fini. Ces résultats portent
sur des encodeurs fixés, sans apprentissage conjoint d'un réseau JEPA.

## AB-01 · Comparaison appariée

[Protocole](protocol.md) · [Données](raw.csv) · [Intervalles à 95 %](summary.csv)
· [Calcul exact](exact.log) · [Revue indépendante](review.md)

A et B prennent chacun quatre valeurs, encodées par deux signes. Chaque bit
de A persiste avec probabilité 99 %. Chaque bit de B se renouvelle à partir
de sa valeur deux pas auparavant, avec 10 % d'inversions. Les deux chaînes
de parités sont indépendantes. La cible Y est le premier bit de B à t+2.
Les 256 répétitions utilisent les mêmes épisodes pour tous les encodeurs.
Chacun renvoie deux coordonnées de variance unitaire. Les nombres de codes
distincts varient, quatre ou seize. Le prédicteur et la sonde par table
apprennent sur 2 048 épisodes et sont testés sur 256 autres par répétition.

| Code | MSE optimale exacte | MSE observée | MSE + 0,03 SIGReg | Précision sur Y |
|---|---:|---:|---:|---:|
| E1 = A | 0,03960 | 0,03741 | 0,41180 | 49,91 % |
| E2 = B | 1 | 1,00226 | 1,37570 | 89,88 % |
| E3 = (2A+B)/√5 | 0,23168 | 0,23217 | 0,35339 | 89,88 % |
| E3u = (A₁,B₁) | 0,51980 | 0,51996 | 0,89153 | 89,88 % |
| E4 = (A₁,A₂ B₁) | 0,51980 | 0,52006 | 0,89082 | 50,27 % |
| E3r = (A+2B)/√5 | 0,80792 | 0,81463 | 0,93579 | 89,88 % |

Le contrôle B₁ à t+1 reste entre 49,8 % et 50,1 %. L'écart E3−E1 de
précision à t+2 est de 39,97 points, IC bootstrap apparié [39,52 ; 40,43].
L'écart de MSE est +0,19475 [0,19387 ; 0,19565]. Avec SIGReg il devient
−0,05841 [−0,06695 ; −0,05003]. Le poids de SIGReg et N importent.
E3r et E3 sont tous deux injectifs et de même loi marginale, mais accordent
des poids différents à la variable prédictible. E1 bat E3r même avec SIGReg.
Le passage à une sonde linéaire par moindres carrés donne 50 % sur E3
et 89,88 % sur E3r. Ce n'est pas une borne sur les classifieurs affines.

### Dérivation et fragilité

Pour Eδ=(A+δB)/√(1+δ²), 0<δ<1, chaque signe de A se lit par le signe
du code, puis B par le résidu. La moyenne conditionnelle de A suivant vaut
0,98 A et celle de B suivant est nulle. Avec r=1−0,98², la MSE vaut
(r+δ²)/(1+δ²). L'excès sur E1 est positif et au plus δ². La précision
optimale pour Y reste 90 % tant que le décodage est exact. Un bruit de rayon
δ/√(1+δ²) peut confondre deux symboles. Pour δ=0,001, un bruit normal
d'écart-type 0,01 fait tomber le décodeur par proximité de 90,07 à 53,08 %.
[Extension exploratoire](followup.md) · [Bruit](noise.csv)

### Pourquoi un simple diagnostic TACM peut échouer

E1, E2, E3u et E4 ont la même loi instantanée uniforme sur le carré.
Toute statistique d'un lot iid d'embeddings seuls a donc la même distribution
pour ces quatre codes. Les seuils calibrés sur E3u sont conditionnels à ce
choix. Le score temporel détecte E1 dans les 256 lots mais rejette aussi tous
les lots E3 pourtant informatifs. Le pont SADL est nul ici avec H=Z.
L'inversion de B₁ modifie E4 dans chaque exemple, pourtant la clé A₂
rend sa lecture impossible. Une intervention signée avec oracle réussit,
mais elle suppose l'accès au facteur caché.

**AB-02.** Avec A₂ uniforme et constant par épisode, multiplier l'intégralité
de B₁ par A₂ conserve sa loi de trajectoire par symétrie globale. E3u et E4
induisent alors exactement la même observation passive sur tout horizon.
Retourner ensemble la clé et B₁ laisse le code inchangé et inverse la cible.
La paire de trajectoires équiprobables rend Y indécidable depuis E4 seul.
L'énumération des 256 chemins à huit pas confirme l'identité des masses.
Il faut que la clé soit indépendante et renouvelée entre épisodes.
Voir [obstructions antérieures de Chen](https://arxiv.org/abs/2612.26987).
Aucune revendication d'originalité.

## AB-03 · Diagnostic conditionnel avec étiquettes différées

Deux tirages indépendants (Z,Y) et (Z′,Y′) donnent un score
Y Y′ 1[Z=Z′]/P(Z). Son espérance est la somme sur z de
P(z) E[Y|z]², soit 0 pour E1/E4 et 0,64 pour les codes utiles.
Utiliser tous les produits entre deux demi-lots ne rend pas les produits
indépendants. Les 512 répétitions sont les unités de comparaison. Seuil de
0,32 choisi d'après les valeurs théoriques. On suppose les probabilités des
codes connues. Aucune intervention sur B requise. L'approche est inspirée
des moments croisés, sans équivalence à un test historique TACM.

| Alertes sur 512 lots de 128 exemples | E1 | E2 | E3 | E3u | E4 | E3r |
|---|---:|---:|---:|---:|---:|---:|
| Moment conditionnel | 512 | 0 | 2 | 1 | 512 | 2 |
| Sonde majoritaire sous 70 % | 510 | 1 | 5 | 0 | 511 | 5 |

À 32 exemples le score rejette 87/512 lots E3 informatifs, à 512 il
n'en rejette aucun. La comparaison n'est pas à faux positifs imposés.
Aucune supériorité générale établie. [Données](conditional.csv) · [Synthèse](conditional.log)

## Reproduction

Depuis la racine, environnement de README.en.md et sources de fetch.sh.
Les commandes de simulation réécrivent leurs CSV, employer une copie de travail.

```bash
export PYTHONPATH=. OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
bash fetch.sh
for script in exact run analyze followup conditional; do
  python "experiments/world_ab/$script.py"
done
```

[World.lean](World.lean), Lean 4.8.0, même mathlib que Control.lean.
Les sept déclarations contrôlent l'algèbre du risque supposé, l'injectivité
et la collision avant normalisation, la symétrie booléenne et les produits par
cellule. La dérivation probabiliste, les mesures et la validité externe sont
distinctes de ces lemmes. [Axiomes](lean.log).
