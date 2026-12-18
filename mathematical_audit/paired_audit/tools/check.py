"""Exact finite counts and an independent finite-state recursion check."""
from fractions import Fraction as F
from itertools import product
from math import comb


def upper(n,b,k,epsilon):
    if k>n-b:
        return F(0)
    value=F(1)
    for t in range(k):
        value*=1-epsilon*F(b,n-t)
    return value


def enumerate_miss(pool,failed,k,e,prefer_bad):
    if not k:
        return F(1)
    chosen=next((x for x in pool if (x in failed)==prefer_bad),pool[0])
    return sum((e/len(pool)+(1-e)*(x==chosen))*
               enumerate_miss(tuple(v for v in pool if v!=x),failed,k-1,e,not prefer_bad)
               for x in pool if x not in failed)


for e in [F(1),F(1,2),F(1,4)]:
    for k in range(1,6):
        actual=enumerate_miss(tuple(range(6)),{1,4},k,e,True)
        assert actual<=upper(6,2,k,e)
        if e==1:
            assert actual==F(comb(4,k),comb(6,k))
    k=next(k for k in range(101) if upper(100,5,k,e)<=F(1,20))
    print('exploration',e,'pairs',k,'upper',float(upper(100,5,k,e)))

# Two independent signs. Both flip with the same action; only one is task-relevant.
states=list(product((-1,1), repeat=2))
for j in (0,1):
    for a in (-1,1):
        assert all(a*s[j]==tuple(a*b for b in s)[j] for s in states)
    best=max(sum(rule[int(s[j]>0)]==s[0] for s in states) for rule in states)
    print('coordinate',j,'best correct',best,'of',len(states))
    assert best==[4,2][j]
