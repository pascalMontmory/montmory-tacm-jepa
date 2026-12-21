# LM-26 · Apprendre un tenseur de transition sans rétropropagation

**21 décembre 2026.** Sur 255 chaînes binaires de zéro à sept bits,
une factorisation retrouve les cinq états du reste modulo cinq.
Elle classe correctement les 3 328 chaînes du test. Le contrôle
complémentaire par gradient avec erreur quadratique atteint aussi 100 %.

[Plan initial](protocol.md) · [Code](run.py) · [Mesures](results/results.csv) ·
[Poids appris](results/model.npz) · [Contrôle complémentaire](results/mse.csv)

## Du tableau des exemples aux poids

On adapte l'[apprentissage spectral de réseaux récurrents du second ordre](https://proceedings.mlr.press/v89/rabusseau19a.html).
Pour un bit b, l'état ligne h devient h A[b]. Le tenseur A de taille
2 × 5 × 5 contient deux matrices. La sortie h W donne cinq scores.
Les deux modèles bilinéaires ont exactement 80 paramètres, dont 5 pour
l'état initial et 25 pour W.

La fonction spectral ne reçoit que le dictionnaire des exemples courts
et un plafond de rang. Elle construit H[p,(s,c)] valant 1 si le mot ps
porte la classe c, sinon 0. Les quinze préfixes et quinze suffixes ont
au plus trois bits. Deux autres matrices utilisent p0s et p1s.
Ces trois tableaux de 15 × 75 réutilisent les mêmes étiquettes.
Une décomposition en valeurs singulières donne H = P S au rang cinq.
Les poids sont calculés directement par A[b] = P⁺ H_b S⁺, où ⁺ désigne
la pseudo-inverse. La ligne du préfixe vide fournit l'état initial et
les cinq colonnes du suffixe vide donnent W.

## Exactitude en pourcentage

| Apprentissage | Entraînement | 8 bits | 16 bits | 32 bits | 64 bits |
|---|---:|---:|---:|---:|---:|
| Spectral, rang 5 | 100 | 100 | 100 | 100 | 100 |
| Même réseau, Adam et entropie croisée | 100 | 98,44 | 77,56 | 51,58 | 31,99 |
| GRU, Adam et entropie croisée | 100 | 99,22 | 84,22 | 63,52 | 49,39 |
| Même réseau, Adam et erreur quadratique, exploratoire | 100 | 100 | 100 | 100 | 100 |

Les lignes Adam donnent les moyennes sur cinq initialisations.
Le [contrôle quadratique](mse.py) a été ajouté après les premiers résultats.
Il garde le réseau bilinéaire et les réglages Adam, et ajuste les sorties
aux vecteurs indicateurs. Les cinq essais réussissent. L'écart initial
ne suffit donc pas à établir un avantage général sur le gradient.
Le plafond 8 redonne un rang effectif 5. À 64 bits, les rangs 2 et 4
réussissent respectivement 205 et 190 essais sur 1 024.

En base de sortie, les matrices W⁻¹ A[b] W reproduisent les dix transitions
r → (2r + b) modulo cinq. L'écart maximal, état initial compris, vaut
2,92 × 10⁻¹⁵ au plus. Une fois arrondi, l'automate vérifié applique donc
la règle à toute longueur par induction. Cette conclusion exacte concerne
l'automate arrondi. Le calcul flottant a été testé jusqu'à 64 bits.

La factorisation de rang cinq a pris environ 0,93 ms dans cette exécution.
Les médianes des 1 000 pas Adam avec entropie croisée sont de 2,20 s et
3,97 s pour le bilinéaire et le GRU. Le nombre de pas est fixe, sans
arrêt dès convergence. Ces durées isolées ne mesurent pas la vitesse à
précision égale. La couverture complète des mots courts et le faible rang
favorisent la méthode spectrale. Une table exhaustive devient vite trop
grande quand l'alphabet grandit. Aucun texte naturel ni JEPA testé ici.

## Reproduction

Avec Python, NumPy 2.2.6 et PyTorch 2.7.1 CPU, depuis ce dossier.
La vérification recalcule les rangs suffisants, contrôle les transitions
sauvegardées et résume les mesures Adam. Les commandes suivantes refont
également les entraînements dans un dossier neuf.

```bash
sha256sum -c protocol.sha256
python check.py results
python run.py /tmp/lm26-repeat
python mse.py /tmp/lm26-repeat/mse.csv
python check.py /tmp/lm26-repeat
```
