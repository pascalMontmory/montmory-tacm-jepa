# AB-12 · Une borne finie pour les audits passifs

18 décembre 2026. Suite d'[AB-11](../../experiments/world_ab10/README.md).
[Preuve Lean](Passive.lean) · [Axiomes](lean.log) · [Calculs exacts](check.log) · [Revue du noyau de la preuve](review.md)

## Question et résultat

L'auditeur reçoit n épisodes indépendants. À chaque épisode, un contexte
K uniforme parmi M possibilités et un signe équitable S sont tirés indépendamment.
Dans le monde utile, Y = S f(K) η. La fonction inconnue f est fixe,
arbitraire, à valeurs ±1. Le signe η vaut +1 avec probabilité 9/10,
indépendamment des autres tirages. Dans le monde nul, Y est un signe
équitable indépendant. On mesure la probabilité de conclure « défaut ».
L'auditeur peut s'abstenir, être aléatoire et retenir toute l'histoire,
sans information préalable sur f ni choix actif des contextes.

Si ce verdict a probabilité au plus α pour **toute** fonction utile fixe,
sa probabilité sous le nul est au plus

    α + (8/25) × n(n−1)/(2M).

Pour 512 épisodes, M=2²⁴ et α=5 %, le plafond vaut 10751/204800,
soit **5,24951171875 %**. C'est une borne supérieure. Le maximum réalisable
à ce budget reste inconnu. La borne précédente par séparation des collisions
simples était de 5,250590 % environ. Le progrès principal est la démonstration
directe pour tout n, qui se passe d'une hypothèse sur le couplage des lois.

## Dérivation vérifiée

1. Représenter les réponses par R = SY. Sous le monde utile, pour chaque K,
   R égale f(K) avec probabilité 9/10. L'espérance exacte d'une règle de
   verdict D à valeurs dans [0,1] se calcule par la récurrence finie
   `audit`. Le nombre D(h) est la probabilité interne de déclarer un défaut.
2. `flip_cost` compare f à f' qui ne change qu'en k. À chaque tirage,
   le risque change d'au plus 0,8/M en plus de l'écart déjà accumulé.
3. `one_step` apparie les fonctions f et f' par involution dans la moyenne
   uniforme sur les fonctions. Pour A et B les espérances après les deux
   réponses, la différence de moyennes est bornée par
   (|A(f)−A(f')|+|B(f)−B(f')|)/5. Après n exemples ce coût est donc
   au plus 0,32 n/M. La moyenne est un outil de preuve, sans hypothèse
   de tirage de f dans le monde réel.
4. `passive` additionne les incréments. `passive_cap` exploite la borne
   de risque pour chaque f. `auxiliary_cap` permet une entrée indépendante
   uniforme sans demander la garantie conditionnellement à chaque entrée.
5. `raw_cap` traite les 512 triplets (K,S,Y) reconstruits depuis l'historique
   et les signes, en codant +1 par false et −1 par true. Le produit est XOR.
   `recover_label` vérifie l'inversion. L'identification de cette construction
   finie avec les hypothèses physiques d'une expérience reste à justifier.
6. `tight_two` donne un témoin exact à deux observations. Signaler un défaut
   si et seulement si les contextes coïncident et les réponses recodées
   divergent. Sa probabilité sous le nul est 1/(2M), contre 9/(50M)
   sous chaque fonction. Leur écart vaut 8/(25M). Le coefficient universel
   8/25 ne peut donc pas être abaissé pour tous les n, M et α simultanément.

## Périmètre et vérification

Le résultat ne porte ni sur la possibilité d'apprendre une classe structurée
de fonctions ni sur un réseau JEPA entraîné. Un rééchantillonnage volontaire
du même contexte viole l'hypothèse des tirages uniformes indépendants.
Les performances de l'audit actif d'AB-11 relèvent d'un autre calcul.
L'originalité de cette borne par rapport à la littérature n'a pas été établie.

La note de relecture examine la première version jusqu'à `finite_cap`.
Les extensions sur les signes et le témoin à deux observations ont été
compilées après cette relecture. Le programme Python recalcule indépendamment
la variation totale sur tous les historiques de 20 petits modèles et
l'égalité à n=2. Il ne simule pas les 2^(2^24) fonctions.

Depuis ce répertoire, avec Python standard et Lean 4.8.0, mathlib
b5eba595428809e96f3ed113bc7ba776c5f801ac compilée et LEAN_PROJECT pointant
sur le projet Lake correspondant :

```bash
set -eo pipefail
python3 check.py | diff -u check.log -
file="$PWD/Passive.lean"
(cd "$LEAN_PROJECT" && lake env lean "$file") | diff -u lean.log -
```
