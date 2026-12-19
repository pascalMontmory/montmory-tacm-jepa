# Contrôle complémentaire après lecture des résultats principaux

Sur les mêmes prédictions et sans modifier la décision principale,
comparer à 2 048 tokens une mémoire glissante des 32 768 derniers tokens
à la mémoire fixe et à la mémoire croissante. La longueur de l'historique
est tenue constante, le nombre de clés distinctes peut varier. À chaque
étape ôter les n-grammes commençant par le token sortant puis ajouter
ceux finissant par le token observé. Garder la même règle de pondération.

Contrôle supplémentaire, repartir avec une table vide et le seul token
initial de chaque bloc de 2 048 cibles, en réinitialisant également les
poids. La mémoire voit alors uniquement les tokens du contexte neuronal.
Ce contrôle change aussi la durée d'adaptation des poids.
