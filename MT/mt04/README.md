# MT-04 · Apprendre sept règles successivement

**21 décembre 2026.** Sur les sept règles de [MT-03](../mt03/), le modèle
cumulatif conserve toutes les réponses correctes dans 14 ordres de présentation.
Il connaît l’identité de la tâche à résoudre. Il utilise un vecteur de départ
par tâche et deux matrices de transition partagées. Avec des suffixes plus
courts, l'exactitude finale descend à 87,13 %.

[Plan initial](protocol.md) · [Calcul](measure.py) · [Résultats](results.csv) ·
[Contrôle exploratoire](sensitivity.md) · [Mesures complémentaires](short.csv)

## Ce que conserve le modèle

À chaque phase, on présente une seule règle. Cinq règles testent si le
nombre de uns est multiple de 2, 3, 4, 5 ou 6. Deux autres testent si
l’entier écrit en binaire est divisible par 3 ou 5. Une même chaîne peut
donc avoir des réponses différentes. L’utilisateur du modèle choisit la
règle par son nom.

Pour une tâche, la matrice H contient les réponses aux concaténations d’un
préfixe p et d’un suffixe s. H₀ et H₁ insèrent un bit entre les deux.
Les trois matrices utilisent 4 479 mots distincts par tâche, de longueur
au plus 17. Le modèle additionne trois produits et conserve la ligne du
préfixe vide pour chaque tâche.

    G = Σ HᵀH
    C₀ = Σ HᵀH₀
    C₁ = Σ HᵀH₁

Ces sommes correspondent aux mêmes produits sur les matrices empilées.
Si V contient les vecteurs propres retenus de G et D leurs valeurs propres,
les transitions sont D⁻¹ Vᵀ Cᵦ V. L’état initial de chaque tâche est sa
ligne mémorisée multipliée par V. La lecture utilise le suffixe vide.
Le sous-espace est recalculé après chaque phase. Seul le témoin par lots
relit les anciens blocs. Les mesures comparent les deux méthodes sur les
mêmes tests. L’équivalence des produits explique leur accord, sans garantir
qu’une base de suffixes donnée suffise pour résoudre toutes les tâches.

## Résultats

Chaque tâche déjà vue est évaluée après chaque phase sur les mêmes
1 024 mots de 24 bits et 1 024 mots de 64 bits. Les 14 ordres sont des
rotations et leurs inverses. Les 802 816 décisions par méthode réutilisent
donc les mêmes 14 336 couples tâche et mot. La colonne initiale mesure
le score moyen immédiatement après l’arrivée de chaque tâche. La perte
maximale est le plus grand recul par rapport au meilleur score antérieur
pour une même tâche dans un même ordre.

| Méthode | Initiale | Finale | Perte maximale en points |
|---|---:|---:|---:|
| Produits cumulés, rang final 18 | 100 % | 100 % | 0 |
| Tous les blocs empilés | 100 % | 100 % | 0 |
| Produits cumulés, rang limité à 6 | 83,22 % | 72,44 % | 46,97 |
| Produits de la dernière tâche | 100 % | 74,03 % | 62,26 |

Au dernier stade, les trois produits et les sept vecteurs occupent
118 128 octets en double précision, contre 730 296 pour les blocs denses
empilés. Chaque tâche supplémentaire ajoute 552 octets à base inchangée.
Ce décompte exclut les objets Python, le modèle dérivé et le calcul
temporaire. Il ne démontre aucun gain face à des étiquettes binaires
compactées. Le programme conserve les blocs pour calculer le témoin.

## Limites et contrôle

Six suites de 6 à 11 uns complètent les 63 suffixes de longueur 0 à 5.
En les retirant, on passe à 4 095 exemples par tâche. Le rang final tombe
à 12. Le modèle cumulatif et le calcul par lots donnent tous deux 87,13 %
à la fin et une perte maximale de 40,38 points. La modification touche
à la fois le nombre et le choix des exemples. Elle ne permet pas de
séparer leurs effets.

L'[audit](audit.py) vérifie les signatures des états de référence,
les transitions, les départs et la lecture à chaque phase. Le plus grand
écart absolu observé est inférieur à 4,15 × 10⁻¹³. Ce contrôle numérique
porte sur ces automates finis. La sélection autonome de la tâche,
l’apprentissage en présence de bruit et l’oubli sur texte libre restent
à évaluer.

## Reproduction

Depuis ce dossier, `python3 check.py results.csv short.csv` recalcule les
indicateurs avec la bibliothèque standard. Avec NumPy 2.2.6, exécuter
`bash replay.sh` pour vérifier les empreintes, régénérer les deux CSV et
contrôler les transitions. Les deux fichiers ont été reproduits octet
par octet localement. Un seuil coupant des valeurs propres égales peut
modifier le témoin de rang six sur une autre plateforme.
