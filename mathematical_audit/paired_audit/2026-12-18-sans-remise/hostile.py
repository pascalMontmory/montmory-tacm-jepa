"""Recherche exacte. Au premier écart, arrêt avec la banque et la politique."""
from fractions import Fraction as F
from itertools import combinations
from math import comb


def extrema(pool, bad, k, e):
    # Tous les choix purs de la composante libre, à chaque histoire ordonnée.
    # Pas de mémoïsation. Les deux extrêmes se calculent séparément.
    if not k:
        return F(1), F(1)
    children = [((F(0), F(0)) if x in bad else
                 extrema(pool - {x}, bad, k-1, e)) for x in sorted(pool)]
    return tuple(e*sum(col)/len(pool)+(1-e)*op(col)
                 for col, op in zip(zip(*children), (min, max)))


for e in map(F, ['0', '1/4', '1/2', '1']):
    cases = 0
    for n in range(1, 7):
        pool = set(range(n))
        for b in range(n+1):
            for bad in combinations(range(n), b):
                target = F(1)
                for k in range(n+1):
                    if k:
                        target *= 1-e*F(b,n-k+1) if k <= n-b else 0
                    lo, hi = extrema(pool, bad, k, e)
                    assert 0 <= lo <= hi == target <= 1, (e,n,bad,k,lo,hi,target)
                    if e == 1:
                        assert lo == F(comb(n-b,k), comb(n,k))
                    cases += 1
    print('epsilon',e,'cases',cases,'mismatches 0')
# Mutation : remise, deux tirages uniformes, un défaut sur deux.
print('replacement control', F(1,2)**2, 'without replacement',
      extrema({0,1}, (1,), 2, F(1))[1])
