# AB-11 · Limite de l'audit passif et intervention appariée

18 décembre 2026, après l'échec hors famille AB-10. Expérience théorique
distincte, sans extrapolation des seuils. Z=(K,S), K uniforme sur M=2^24
contextes, S un signe indépendant équitable. B est le signe de tâche courant.
Sous le modèle nul, chaque B est équitable indépendant. Dans le modèle utile,
B=S f(K) pour une fonction fixe f à valeurs ±1. Y=Bη, bruit indépendant,
P(η=1)=0,9. La meilleure précision avec f connue est 90 %, contre 50 %
sous le modèle nul. Toute f donne une cible marginalement équilibrée.

Audit passif : n=512 épisodes iid. Pour une règle arbitraire pouvant
s'abstenir, borner la probabilité de conclure « défaut » sous le modèle nul
si cette conclusion a probabilité au plus 5 % pour chaque f utile.
Mélanger uniformément les fonctions pour coupler les expériences hors collisions.
Vérifier sur un espace réduit par énumération exhaustive.

Audit actif : pour chaque contexte tiré, imposer S=+1 puis S=−1 avec même K,
même f et bruits indépendants. Hypothèse structurelle forte, accès aux
interventions requis. Compter les réponses Y opposées. Sur 16, 32, 64 et
256 paires, calculer les probabilités exactes des trois verdicts. Rejeter le
nul dans la queue supérieure de niveau 5 %, le modèle utile dans la queue
inférieure de niveau 5 %. Si les deux ou aucun ne sont rejetés, s'abstenir.
Rapporter sans sélection les quatre budgets. Les risques s'appliquent par
budget fixé, pas à une suite de lectures optionnelles. Inclure un témoin
d'échec si f change entre les deux interventions.
