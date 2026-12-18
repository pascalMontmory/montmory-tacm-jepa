# 18 décembre 2026 · Test préalable exact

Sur quatre fonds et deux bits cibles équiprobables, énumérer les 2⁸ encodeurs binaires.
Chercher une erreur optimale strictement positive sans collision à fond fixé.
Sur toutes les paires 0 × 1, exiger zéro violation de E ≤ C ≤ 4E où E est
le nombre minimal d'erreurs parmi les quatre lecteurs et C le nombre de
collisions. Vérifier séparément E3r et E4 sur les signes A₁,A₂ et B₁.
Bruit indépendant 1/10 pour le score futur uniquement. Aucun ajustement.

Extension après dénombrement, avant calcul des risques. Pour E4, comparer
le produit à une récursion sur sous-ensembles de paires, favorisant toujours
une paire saine si possible (oracle hostile), pour ε=1/2 et 1, k=0 à 13.
Exiger égalité exacte partout et relever le premier risque ≤ 1/20.
