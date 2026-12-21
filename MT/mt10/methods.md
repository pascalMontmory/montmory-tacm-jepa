# Comment reproduire MT-10

Les expériences utilisent Python, NumPy 2.2.6 et SciPy 1.15.3 sur CPU.
Depuis ce dossier, le contrôle agrégé ne requiert que Python 3.

```bash
python3 check.py results
```

Pour tout rejouer, préparer les textes des deux séries. Les téléchargements
sont facultatifs si les deux dossiers correspondent aux empreintes publiées.
Les éditions des fichiers en ligne peuvent évoluer.

```bash
(cd ../mt06 && bash fetch.sh /tmp/mt10-books)
bash fetch-extra.sh /tmp/mt10-extra
bash replay.sh /tmp/mt10-books /tmp/mt10-extra
```

Le script contrôle les empreintes, exécute quatre tests techniques et
régénère les dix CSV dans un dossier temporaire. Les quatre premiers
livres sont traités en parallèle. Le calcul de la base singulière et
les derniers chiffres des pertes peuvent varier selon les bibliothèques.

## Contextes et comptage

Chaque ouvrage possède son propre modèle appris sur les 80 premiers
pour cent de ses octets UTF-8. Les 10 % suivants sont réservés à la
validation et la fin au test. Les fréquences restent fixes après
l’apprentissage. Les clés sont calculées avant la lecture de l’octet
cible. Le décodeur conserve les octets déjà vus d’un caractère incomplet.
Chaque suite de lettres Unicode constitue un mot. La ponctuation et
les blancs sont conservés dans les séparateurs.

Par exemple, avant le x dans « Un été, très doux », les quatre contextes
sont « ès dou », « dou » avec son espace initial, « très dou » et
« été, très dou ». Le deuxième niveau peut donc raccourcir la mémoire.
La quatrième clé contient les deux mots terminés et le début du suivant,
sans notion sémantique prédéfinie. Le témoin en octets utilise les 6, 8,
12 et 16 derniers octets, sans décodage.

## Projection et interpolation

Pour chaque niveau, C contient les comptages par contexte et prochain
octet. La variante fréquentielle divise chaque ligne par sa somme.
La variante spectrale calcule R = √C terme à terme. Les colonnes de V
sont les r premiers vecteurs propres de RᵀR. Pour un contexte donné,
la ligne z = R[contexte] V est un vecteur de r coordonnées. Les scores
sont les carrés des coordonnées de z Vᵀ, divisés par la norme au carré
de z. La projection porte uniquement sur l’axe des sorties. Chaque
contexte est une clé distincte. Un contexte inconnu revient au niveau
précédent, de même qu'une norme au carré inférieure ou égale à 10⁻²⁰.

La distribution initiale est le 5-gramme lissé de MT-06. Chaque niveau
combine sa prédiction locale avec la précédente en donnant un poids
N/(N+a) à la prédiction locale, où N est le nombre d’occurrences de la
clé dans l’apprentissage. La couverture est la proportion des positions
de test dont la clé est connue. La colonne valid exclut aussi les
projections de norme négligeable.

Le rang et la masse de rappel a minimisent la perte de validation au
dernier niveau. Les CSV des grilles conservent les 30 réglages par livre.
Les deux hiérarchies linguistiques ont retenu a = 10 sur les quatre
premiers livres et la projection a retenu le rang 64, maximum de la grille.
Le témoin en octets a retenu a = 30 sauf sur Descartes (10).
Les quatre autres textes utilisent les réglages préfixés dans le
[plan de confirmation](confirmation.md), sans nouvelle sélection.

Le code teste les clés Unicode et la causalité, recalcule des comptes
à la main sur une chaîne courte et confronte la projection à une SVD
directe sur une matrice synthétique. Les tableaux rapportent les pertes
moyennes pondérées par le nombre d’octets de test. Aucune égalité de
coût ou de mémoire n’est postulée.
