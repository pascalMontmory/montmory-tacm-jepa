# MT-11 · Calcul et reproduction

Le [programme](mixture.py) réutilise le lecteur et le 5-gramme de
[MT-06](../mt06/) ainsi que les clés de contexte et les projections de
[MT-10](../mt10/). Chaque texte est traité séparément. Les 80 premiers
pour cent de ses octets UTF-8 servent à compter les occurrences et
calculer les projections. Les 10 % suivants servent à apprendre les
poids de mélange. Les 10 % finaux servent uniquement au test. Les octets
précédents sont disponibles pour constituer les contextes aux frontières.

## Des observations aux neuf distributions

Le 5-gramme lissé fournit une distribution B sur les 256 octets possibles.
Les huit autres sources utilisent les quatre longueurs de contexte brut
et les quatre contextes linguistiques de MT-10. Si une clé apparaît
N fois dans le premier segment avec une distribution locale Q, sa
prédiction vaut (N Q + B)/(N + 1). Une clé absente redonne B.

Dans la variante spectrale, seules les quatre distributions linguistiques
sont projetées. La projection utilise les 64 premiers vecteurs singuliers
droits de la matrice des racines des comptages. On élève ensuite les
coordonnées reconstruites au carré et on normalise. Si leur somme
ne dépasse pas 10⁻²⁰, la distribution revient à B. La variante
fréquentielle conserve tous les comptages sans projection.

Dans les deux cas, les probabilités des sources restent strictement
positives. Le programme conserve seulement la probabilité attribuée à
l’octet observé pour calculer les pertes et les responsabilités. Les
indices de contexte sont formés avant la lecture de cet octet.

## Apprentissage des poids

Pour un octet observé i, la source j lui attribue la probabilité pᵢⱼ.
Avec les poids w du groupe de cette position, sa responsabilité vaut

    rᵢⱼ = wⱼ pᵢⱼ / Σₖ wₖ pᵢₖ.

Une mise à jour additionne les responsabilités dans le groupe et ajoute
une masse de rappel λ répartie selon un vecteur de référence v.

    wⱼ ← (Σᵢ rᵢⱼ + λ vⱼ) / (nombre de positions du groupe + λ).

Le mélange global part de poids uniformes avec λ = 1 et v uniforme.
Le mélange local utilise les poids globaux comme départ et référence
avec λ = 256. Chaque ajustement utilise 32 itérations. Les poids sont
ensuite figés. Une classe absente du segment de calibration reprend les
poids globaux. On n’ajuste aucun paramètre sur la fin du texte.

Les 60 classes correspondent à 5 × 4 × 3 possibilités. L’identifiant
est 12 L + 3 M + P. L indexe la plus grande longueur brute avec au moins
deux occurrences (aucune, 6, 8, 12, 16). M classe le nombre de lettres
déjà lues du mot courant (0, 1–2, 3–5, 6 ou plus). P classe les occurrences
de la clé avec deux mots précédents (0, 1–3, 4 ou plus). Le témoin en
octets utilise seulement L. Il diffère donc aussi par le nombre de classes.

Dans les fichiers de poids, positions donne le nombre d’octets du test
qui utilisent la ligne. Le choix unique retient la source de poids maximal
et tranche les égalités selon l’ordre des colonnes. Plusieurs sources
peuvent revenir à B à la même position. Le poids d’une source ne mesure
donc pas son apport marginal.

## Reproduction

Le calcul des tableaux à partir des 16 CSV demande uniquement Python 3.

```bash
python3 check.py results
```

Le rejeu utilise NumPy 2.2.6 et SciPy 1.15.3 sur CPU. Les téléchargements
sont facultatifs avec les fichiers de MT-10 déjà vérifiés. Les sources
en ligne peuvent évoluer.

```bash
(cd ../mt06 && bash fetch.sh /tmp/mt11-books)
(cd ../mt10 && bash fetch-extra.sh /tmp/mt11-extra)
bash replay.sh /tmp/mt11-books /tmp/mt11-extra
```

Les tests couvrent les frontières UTF-8, les indices de classe, les
mises à jour de poids, les classes vides, l’invariance à la permutation
des sources, la causalité et la séparation entre calibration et test.
Le script refait les calculs dans un répertoire temporaire, puis compare
les pertes par blocs et les poids octet par octet. Les derniers chiffres
peuvent varier selon les bibliothèques. Pour compter les égalités,
check.py tolère un écart de 10⁻¹² bit par octet et de 10⁻⁹ bit par bloc.
