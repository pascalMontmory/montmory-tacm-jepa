"""Exact finite checks, independent of Lean; no stochastic simulation."""
from fractions import Fraction as F
from itertools import product
from math import comb, prod


def comparison(m,n):
    # For each ordered key path, integrate all latent functions, aggregating
    # responses sharing a key before summing over the response cube.
    tv=F(0)
    for ks in product(range(m),repeat=n):
        counts=[ks.count(k) for k in range(m)]
        delta=0
        for obs in product([0,1],repeat=n):
            pos=[sum(b for k,b in zip(ks,obs) if k==a) for a in range(m)]
            weight=prod(9**p+9**(r-p) for p,r in zip(pos,counts))
            # denominator 2^m * 10^n for both models
            delta+=max(0,2**m * 5**n - weight)
        tv+=F(delta,2**m*10**n*m**n)
    bound=F(8,25)*comb(n,2)/m
    assert tv<=bound
    if n==2: assert tv==bound
    print(m,n,tv,bound)

for m in range(1,5):
    for n in range(1,6):
        comparison(m,n)
ceiling=F(1,20)+F(8,25)*comb(512,2)/2**24
assert ceiling==F(10751,204800)
print('cap',ceiling,'percent',float(100*ceiling))
