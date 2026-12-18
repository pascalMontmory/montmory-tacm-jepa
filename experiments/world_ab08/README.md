# AB-08 et AB-09 · Quand un diagnostic confond interaction et perte d’information

**La tâche peut rester réalisable alors que le diagnostic donne une alerte.**
La correction cubique augmente la détection sur la famille calibrée. Elle
échoue sur la parité à quatre facteurs. Ces observations concernent des codes
synthétiques et des cibles connues. Aucun modèle JEPA n'a été entraîné.

## Monde et obstruction

[Protocole AB-08](protocol.md) · [Calcul exact](exact.log) · [Lean](Parity.lean)

Le bit caché B commande une cible future Y, identique avec probabilité 0,9.
Les quatre signes d'un code Pp sont indépendants en loi marginale et le produit
des p premiers restitue B pour p de 1 à 4. Dans P0, B est indépendant du code.
Le bruit indépendant ajouté aux quatre coordonnées a pour écart-type 0,35.
Douze autres coordonnées normales indépendantes et une rotation aléatoire
commune aux exemples du lot cachent les axes privilégiés.

Un monôme de degré inférieur à p omet au moins un signe utile. Son produit
avec Y est de moyenne nulle. À l'ordre p, exactement p! composantes du tenseur
de moments croisés valent 0,8 dans le repère initial. L'espérance de la
statistique Uₚ, moyenne sur les paires distinctes de YᵢYⱼ⟨Zᵢ,Zⱼ⟩ᵖ, vaut donc
0,64 p! pour Pp. La rotation préserve la norme. Les quatre lemmes Lean
vérifient des identités sur les huit coins du cube pour des lectures affines
et la différence de deux cubes de signes pour le quatrième ordre. Ils ne
vérifient pas la simulation ni le risque statistique. [Axiomes](lean.log).

## Correction

On remplace g³, g=⟨x,y⟩, par g³−3g‖x‖²‖y‖²/(d+2). Cela enlève les traces
du tenseur cubique, qui sont nulles pour le signal P3 en population. Cette
projection harmonique est classique, voir [De Bie et al.](https://biblio.ugent.be/publication/8530997/file/8530998.pdf).
On note H₃ la moyenne pondérée par les produits de cibles après correction.
La comparaison porte sur max(U₁,U₂/8,H₃/48) contre max(U₁,U₂/8,U₃/48).
Les constantes sont fixées empiriquement. Les méthodes sont invariantes par
rotation. Cela ne garantit pas la puissance pour une nouvelle dépendance.

## Observations

Le [pilote](summary.csv) montre que l'ancienne règle limitée aux ordres 1 et 2,
calibrée sur P1 et P2, rejette à tort 1 023 des 1 024 lots P3 de 256 exemples.
L'ajout de P3 à la calibration réduit cette erreur mais prive l'ancienne règle
de pouvoir discriminant. D'où la validation sur d'autres graines.

[Protocole AB-09](validation.md) · [Scores](validation.csv) · [Résultats](decision.log) · [Revue indépendante](review.md)

Chaque cellule donne les alertes sur 2 048 lots de 256 exemples par code.
La calibration utilise 1 999 lots par code utile P1, P2, P3 et par méthode.

| Diagnostic | P0 à détecter | P1 utile | P2 utile | P3 utile | P4 utile hors calibration |
|---|---:|---:|---:|---:|---:|
| Ordres 1 et 2 | 56 | 0 | 0 | 64 | 59 |
| Avec cubique brut | 1 227 | 0 | 0 | 81 | 1 233 |
| Avec cubique sans trace | 1 800 | 0 | 0 | 77 | 1 795 |
| Gaussien | 68 | 0 | 0 | 61 | 71 |
| Polynomial | 87 | 0 | 0 | 67 | 96 |

Seul le contraste cubique corrigé contre brut a été fixé pour confirmation.
La différence appariée de 27,98 points a une borne basse de 25,08 points
(arrondi conservateur). La plus grande borne haute des fausses alertes dans
la famille calibrée est de 4,89 %. Les six bornes unilatérales sont simultanées
au niveau 95 % par Bonferroni, conditionnellement à la calibration.
Les résultats ne sont pas directement comparables aux taux d'AB-07, qui
employait d'autres codes et 128 exemples.

**Test de rupture.** P4 suscite 87,65 % d'alertes. En contrôle supplémentaire
après validation, la lecture du produit des quatre signes après inversion de
la rotation atteint 89,35 % de précision sur 524 288 exemples, contre 89,32 %
théoriques. Cet [oracle](oracle.log) utilise la rotation cachée. Il démontre
qu'une information existe, sans établir qu'un apprenant la retrouvera.
Une alerte signale ici une insuffisance du signal mesuré aux ordres choisis.
Elle ne suffit pas pour déclencher automatiquement une correction de l'encodeur.

## Reproduction

Dans un environnement avec Python 3.11 et les versions NumPy et SciPy du
projet, copier les scripts dans un dossier vide pour préserver les sorties.
Les générateurs refusent d'écraser les CSV de scores.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
work=$(mktemp -d)
cp experiments/world_ab08/*.py "$work/"
cd "$work"
for script in exact run report validate decide tensor oracle check09; do
  python "$script.py" || exit 1
done
```

Le contrôle standard check09.py relit les CSV et recalcule les bornes par
queues binomiales entières. Le calcul tensoriel explicite vérifie 56 cas,
avec [erreurs absolues](tensor.log) inférieures à 3 × 10⁻¹⁴.
Lean 4.8.0, mathlib b5eba595428809e96f3ed113bc7ba776c5f801ac, commande
lake env lean avec chemin absolu de Parity.lean depuis mathlib compilé.
