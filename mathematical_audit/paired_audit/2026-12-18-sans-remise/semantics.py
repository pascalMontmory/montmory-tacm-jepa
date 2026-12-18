"""Plan fixé avant exécution. Axe +x, départ zéro, cible x=a, marge 1.
Deux fonds ±1, mêmes commandes a=±1. Invariance exacte des déplacements.
Oracles attendus (échecs de marge par paire, commandes sensibles au fond,
paires sans opposition stricte). Arrêt au premier écart.
"""
from itertools import product

cases = [
    ('exact', lambda a,b: a, (0,0,0)),
    ('reversed', lambda a,b: -a, (2,0,0)),
    ('background', lambda a,b: b, (2,2,2)),
    ('shortcut', lambda a,b: a*b, (1,2,0)),
    ('gain', lambda a,b: (2+b)*a, (0,2,0)),
]
signs = (-1,1)
for name, move, expected in cases:
    x = {(a,b):move(a,b) for a,b in product(signs, repeat=2)}
    failures = sum(not (x[1,b]>=1 and x[-1,b]<=-1) for b in signs)
    # Contrôle équivalent par produit scalaire signé.
    assert failures == sum(min(a*x[a,b] for a in signs)<1 for b in signs)
    sensitive = sum(x[a,-1]!=x[a,1] for a in signs)
    same = sum(x[-1,b]*x[1,b]>=0 for b in signs)
    print(name, x, failures, sensitive, same)
    assert (failures, sensitive, same) == expected
