# MT-12 · Créer, élaguer et fusionner une mémoire de suffixes

**21 décembre 2026.** Sur les huit textes, écarter les suffixes peu
utiles réduit à la fois la perte et la taille de la mémoire complète.
Le critère principal est atteint. La fusion exacte des distributions
préserve les probabilités, mais son index général prend plus de place
que les lignes supprimées. Le meilleur compromis de stockage mesuré
vient d’un codage spécial des contextes ayant un seul successeur.

[Plan initial](protocol.md) · [Calcul](memory.py) · [Mesures](results/)
· [Contrôle de stockage](compact.md) · [Tests](test_model.py)

## Résultat à profondeur maximale de 16 octets

Les tailles additionnent les tableaux numériques des huit modèles
indépendants. Les pertes sont pondérées par les 578 671 octets de test.
Une perte plus faible indique une meilleure prédiction.

| Modèle | Clés | Lignes de distribution | Octets du modèle | Bits par octet prédit |
|---|---:|---:|---:|---:|
| Complet | 1 569 786 | 1 569 786 | 41 351 426 | 2,35435 |
| Après élagage | 281 000 | 281 000 | 7 316 678 | 2,00520 |
| Après élagage et fusion exacte | 281 000 | 148 179 | 8 165 564 | 2,00520 |
| Après projection au rang 64 | 281 000 | 148 179 | 81 061 153 | 2,00732 |
| Codage compact exploratoire | 281 000 | 96 529 sorties uniques encodées directement et 184 471 autres lignes | 6 932 098 | 2,00520 |

L’élagage seul économise 82,31 % de l’espace et réduit la perte de
14,83 %. La fusion complète ajoute 848 886 octets par rapport au modèle
élagué, malgré la réduction du nombre de lignes. La projection dense
améliore cinq résultats individuels mais dégrade la moyenne pondérée.
La taille de ses vecteurs de 64 nombres en double précision pénalise
les distributions ayant très peu de sorties.

Le [codage exploratoire](compact.py) évite le coût d’un index général.
Il sépare les suffixes à successeur unique, mémorise directement leur
octet et leur effectif et conserve le format creux pour les autres.
La relecture du flux binaire reproduit chaque clé et chaque compte.
Les [tailles constatées](results/compact.csv) correspondent à un gain
de 83,24 % sur le modèle complet. Ce contrôle a été ajouté après
l’analyse des résultats principaux.

## Profondeur et repères

| Profondeur maximale | Complet | Élagué et fusionné | Projection |
|---|---:|---:|---:|
| 1 | 3,44121 | 3,44123 | 3,44407 |
| 2 | 2,74749 | 2,74762 | 2,75187 |
| 4 | 2,11526 | 2,09250 | 2,09580 |
| 8 | 2,23395 | 2,00233 | 2,00465 |
| 16 | 2,35435 | 2,00520 | 2,00732 |

Le meilleur point observé après élagage est à huit octets. Les tailles
du tableau précédent et des CSV concernent le modèle entier à 16 octets.
Les profondeurs intermédiaires limitent uniquement la lecture du modèle.
Les prototypes spectraux sont communs aux cinq évaluations.

| Série | Complet à 16 | Élagué à 16 | Spectral à 16 | MT-11 local |
|---|---:|---:|---:|---:|
| Quatre livres de MT-06 | 2,13136 | 1,78207 | 1,78633 | 1,70202 |
| Quatre textes supplémentaires | 2,67442 | 2,32547 | 2,32451 | 2,20061 |

[MT-11](../mt11/) reste plus précis sur chaque livre, avec 1,90676 bit
par octet au total. Il exploite aussi les 10 % de calibration pour
apprendre des poids. MT-12 n’utilise ces octets que comme historique
avant le test. Aucune comparaison de taille avec MT-11 n’est établie.

## Comment la mémoire est construite

Sur les premiers 80 % de chaque texte, le programme allonge les suffixes
un octet à la fois. Il exige quatre occurrences avec successeur. Il ne
reçoit ni vocabulaire ni frontières de mots. La distribution de départ
est la fréquence des octets avec une unité de masse uniforme. À chaque
suffixe connu, la probabilité d’un octet y devient

    (compte(y) + D × probabilité précédente(y)) / (N + D)

où N compte les occurrences et D les successeurs distincts.
Pour décider si le suffixe vaut la peine d’être conservé, chaque
observation est retirée des comptes qui servent à la noter, y compris
aux niveaux plus courts. Le suffixe est retenu au-delà d’un bit de gain
cumulé sur ces observations. Les descendants restent candidats même si
leur suffixe parent est rejeté. Les fenêtres se chevauchent et la liste
des candidats demeure fixe. Cette estimation interne ne remplace donc
pas le test sur les 10 % finaux.

Deux histogrammes proportionnels ont la même distribution et le même D.
La division des comptes par leur PGCD donne une clé commune. Conserver N
par suffixe permet alors de retrouver exactement le poids d’interpolation.
Le programme vérifie l’égalité des probabilités des cibles aux cinq
profondeurs avec une tolérance de 10⁻¹².

La variante spectrale projette les racines des distributions pondérées par
leur support total sur les 64 premières directions singulières. Elle met
les coordonnées reconstruites au carré et normalise comme dans MT-10.
Les mesures de stockage comprennent les clés, comptes, indices et tables
utilisés pour la prédiction. Elles excluent les objets Python, les calculs
temporaires et le pic mémoire pendant l’apprentissage. La création et la
suppression se font pendant la construction initiale, sans mise à jour
pendant le test.

## Reproduction

Depuis ce dossier, le contrôle agrégé utilise uniquement Python 3.

```bash
python3 check.py results
```

Le rejeu utilise NumPy 2.2.6 et SciPy 1.15.3 sur CPU. Les téléchargements
sont facultatifs avec les fichiers déjà vérifiés de MT-10.

```bash
(cd ../mt06 && bash fetch.sh /tmp/mt12-books)
(cd ../mt10 && bash fetch-extra.sh /tmp/mt12-extra)
bash replay.sh /tmp/mt12-books /tmp/mt12-extra
```

Le contrôle indépendant sur une chaîne courte vérifie les histogrammes,
les décisions d’élagage et la prédiction causale. Il couvre aussi les
octets nuls, la fusion des proportions et le décodage compact. Les quatre
tests ont réussi. Les neuf fichiers CSV ont été reproduits octet par
octet localement. Les arrondis spectraux peuvent varier selon la machine.
