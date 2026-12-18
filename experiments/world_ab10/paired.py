"""Exact finite calculations. No floating point used for decisions."""
from fractions import Fraction as F
from itertools import product
from math import comb
from collections import Counter
import csv
from pathlib import Path


def compare_small():
    # Integrate signs out by recoding outcomes as S*Y, a bijection for fixed S.
    # Enumerate K, f and all noise outcomes with common denominator.
    M,n=4,3
    keys=list(product(range(M),repeat=n))
    functions=list(product([-1,1],repeat=M))
    null=F(1,(2*M)**n)
    tv=F(0)
    for ks in keys:
        law=Counter()
        for f in functions:
            for eta in product([-1,1],repeat=n):
                outputs=tuple(f[k]*e for k,e in zip(ks,eta))
                law[outputs]+=9**eta.count(1)
        for y in product([-1,1],repeat=n):
            mass=F(law[y],len(keys)*len(functions)*10**n)
            if len(set(ks))==n:
                assert mass==null
            tv+=abs(mass-null)/2
    collision=F(sum(len(set(k))<n for k in keys),len(keys))
    assert tv<=collision
    print('small TV',tv,'collision',collision)


def binomial(n,p):
    return [comb(n,k)*p**k*(1-p)**(n-k) for k in range(n+1)]


def conclusions(n):
    alpha=F(1,20)
    null=binomial(n,F(1,2))
    useful=binomial(n,F(41,50))
    hi=min(k for k in range(n+2) if sum(null[k:])<=alpha)
    lo=max(k for k in range(-1,n+1) if sum(useful[:k+1])<=alpha)
    for name,law in [('null',null),('useful',useful),('changing_key',null)]:
        probs=Counter()
        for k,mass in enumerate(law):
            a,b=k>=hi,k<=lo
            probs['unsure' if a==b else 'signal' if a else 'defect']+=mass
        assert sum(probs.values())==1
        assert probs['defect' if name=='useful' else 'signal']<=alpha
        yield [n,hi,lo,name,*[probs[key] for key in ('signal','defect','unsure')]]


if __name__=='__main__':
    compare_small()
    M=2**24
    n=512
    distinct=F(1)
    for i in range(n):
        distinct*=F(M-i,M)
    collision=1-distinct
    union=F(comb(n,2),M)
    assert collision<=union
    print('collision',float(collision),'union',union,'defect cap',float(F(1,20)+collision))
    with Path(__file__).with_name('paired.csv').open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['pairs','hi','lo','model','signal','defect','unsure'])
        for m in (16,32,64,256):
            for row in conclusions(m):
                writer.writerow(row)
                print(*row[:4],*[round(float(x),8) for x in row[4:]])
