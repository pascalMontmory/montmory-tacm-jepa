# MT-02 · Retrouver le départ, le mot ou l’arrivée

**21 décembre 2026.** Avec 128 exemples sur 255, le modèle spectral
reconstruit toutes les réponses aux 2 585 questions sur chacun des
100 tirages de confirmation des deux relations. Avec 64 exemples,
seule la première relation atteint le seuil prévu de 90 tirages parfaits.

[Protocole](protocol.md) · [Calcul](measure.py) · [Résultats](results.csv) ·
[Plan de confirmation](holdout.md) · [Confirmation](holdout.csv)

## Ce que le modèle apprend

Chaque observation donne un mot de zéro à sept bits et sa classe finale
depuis l’état zéro. La [méthode de MT-01](../mt01/) complète les matrices
de Hankel, calcule les transitions puis choisit une destination par état
et par bit. Le témoin lit directement les couples de mots observés qui
diffèrent par l’ajout d’un bit. Les deux utilisent les mêmes exemples.

Un modèle produit un tableau booléen de taille 5 × 256 × 5. Chaque case
indique si le mot de huit bits relie le départ à l’arrivée. On fixe deux
axes et on demande toutes les valeurs possibles sur le troisième.
Une réponse incomplète ou contenant un seul élément en trop échoue.

- 1 280 questions portent sur l’arrivée.
- 1 280 portent sur le départ.
- 25 demandent la liste complète des mots reliant deux états.

La première relation calcule le reste modulo cinq. Dans la seconde,
plusieurs états peuvent aboutir au même résultat. Par exemple, après
huit bits nuls, les cinq départs conduisent à zéro. L’arrivée un est
impossible. La réponse exacte est alors l’ensemble vide.

## Tirages parfaits lors de l’étude initiale

| Relation et méthode | 26 exemples | 64 | 128 | 255 |
|---|---:|---:|---:|---:|
| Modulo cinq, spectral | 0/20 | 20/20 | 20/20 | 20/20 |
| Modulo cinq, témoin | 0/20 | 0/20 | 20/20 | 20/20 |
| États fusionnés, spectral | 0/20 | 16/20 | 20/20 | 20/20 |
| États fusionnés, témoin | 0/20 | 3/20 | 15/20 | 20/20 |

## Confirmation sur 100 nouvelles permutations

Les trois colonnes centrales indiquent la proportion moyenne de réponses
exactes par direction. La dernière exige un tirage entièrement correct.

| Relation | Exemples | Méthode | Départ | Mot | Arrivée | Parfaits |
|---|---:|---|---:|---:|---:|---:|
| Modulo cinq | 64 | Spectral | 95,98 % | 95 % | 97,09 % | 95/100 |
| Modulo cinq | 64 | Témoin | 23,07 % | 14 % | 42,07 % | 14/100 |
| Modulo cinq | 128 | Spectral | 100 % | 100 % | 100 % | 100/100 |
| Modulo cinq | 128 | Témoin | 100 % | 100 % | 100 % | 100/100 |
| États fusionnés | 64 | Spectral | 94,80 % | 82,04 % | 94,72 % | 82/100 |
| États fusionnés | 64 | Témoin | 65,31 % | 10 % | 57,74 % | 10/100 |
| États fusionnés | 128 | Spectral | 100 % | 100 % | 100 % | 100/100 |
| États fusionnés | 128 | Témoin | 98,25 % | 94 % | 98,38 % | 94/100 |

À 64 exemples, le spectral gagne 82 tirages et en perd un face au témoin
sur le modulo cinq. Sur les états fusionnés, il gagne 74 tirages et en
perd deux. À 128 exemples, les bilans sont de 0 gain et 0 perte, puis
de 6 gains et 0 perte.

Pour les états fusionnés à 64 exemples, les 800 questions sans départ
possible obtiennent 98,45 % de réponses exactes, les 126 à réponse unique
87,44 % et les 354 à réponses multiples 89,14 %. Le score global masque
donc la difficulté des cas où une solution existe.

Les trois directions interrogent la même relation apprise. Une table
exacte dans une direction complète l’est nécessairement dans les deux
autres. L’inversion énumère les candidats et suppose les cinq états
connus. Le coût augmente exponentiellement avec le nombre de bits
manquants. Ces résultats ne démontrent pas un raisonnement inverse sur
texte libre. Les nouveaux tirages changent uniquement le jeu observé.

## Interroger un modèle et reproduire

Depuis ce dossier, le modèle par défaut utilise 128 exemples et la graine
4100. Les deux options disponibles sont `--n` et `--seed`.

```bash
python3 query.py merge '?' 00000000 0
python3 query.py merge '?' 00000000 1
python3 query.py merge 2 '?' 0
python3 query.py merge 2 00000000 '?'
python3 check.py results.csv holdout.csv
```

Le contrôle reconstruit les ensembles par parcours des transitions
en Python standard. Avec NumPy 2.2.6, `bash replay.sh` vérifie les
empreintes et compare les deux CSV recalculés octet par octet. Ce rejeu
a réussi sur la machine de mesure.
