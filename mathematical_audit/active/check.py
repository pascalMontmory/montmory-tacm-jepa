"""Exact AB-13 evaluation, Python standard library only."""
import csv
from fractions import Fraction as F
from math import comb
from itertools import accumulate, product
import sys


def cdf(n, p):
    a, b = p.numerator, p.denominator
    terms = [comb(n, i)*a**i*(b-a)**(n-i) for i in range(n+1)]
    # Independent convolution with integer weights.
    row = [1]
    for _ in range(n):
        row = [(b-a)*x+a*y for x,y in zip(row+[0], [0]+row)]
    assert terms == row and sum(row) == b**n
    return [F(s,b**n) for s in accumulate(terms)]


def threshold(values):
    return max(i for i,s in enumerate(values) if s <= F(1,20))


def witness(d):
    # Enumerate (drift, error1, error2) and the fair initial rule.
    law = {x:F(0) for x in product([-1,1],repeat=2)}
    for flip, e1, e2 in product([0,1],repeat=3):
        mass = {(0,0,0): F(4,5)-d, (1,0,0):d,
                (0,1,0):F(1,10), (0,0,1):F(1,10)}.get((flip,e1,e2),F(0))
        for sign in [-1,1]:
            law[sign*(-1)**e1, -sign*(-1)**(flip+e2)] += mass/2
    assert sum(law.values()) == 1
    if d == F(3,10):
        assert set(law.values()) == {F(1,4)}
    q = sum(p for (x,y),p in law.items() if x != y)
    assert q == F(4,5)-d
    return q


out = csv.writer(sys.stdout,lineterminator='\n')
out.writerow('pairs delta floor cutoff risk power iid82_cutoff iid82_stressed_risk marginal_only_risk'.split())
for n in [16,32,64,256]:
    null = cdf(n,F(1,2))
    old = threshold(cdf(n,F(41,50)))
    for d in map(F,['0','.1','.2','.25','.3']):
        q = witness(d)
        worst = cdf(n,q)
        t = threshold(worst)
        assert worst[t] <= F(1,20) < worst[t+1]
        # One shared atom across all pairs gives either zero or n successes.
        assert 0 <= t < n and 1-q > F(1,20)
        out.writerow([n,d,q,t,worst[t],null[t],old,worst[old],1-q])
