"""Enumerate every two-input bit map and exact label budgets."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product, accumulate
from math import comb
from pathlib import Path
import csv


def rows(g):
    counts = [defaultdict(Counter) for _ in range(3)]
    for b,k,n in product(range(2),repeat=3):
        z = g[2*b+k]
        table = tuple((s,z^s) for s in range(2))
        assert table[0][0]==0 and table[1][0]==1 and table[0][1]!=table[1][1]
        for c,x in zip(counts,[table,(table,g[k]),(table,g[2+k])]):
            c[x][b^n] += 1 if n else 9
    dist = {t:sum(c.values()) for t,c in counts[0].items()}
    assert sum(dist.values())==40
    p = F(dist.get(((0,1),(1,0)),0),40)
    scores = [F(sum(max(c.values()) for c in m.values()),40) for m in counts]
    # Independent calculation from B-conditional numbers of ones.
    assert scores[0]==F(1,2)+F(abs(sum(g[:2])-sum(g[2:])),5)
    return [''.join(map(str,g)),p,*scores]


def budgets():
    for m in range(1,65):
        u = list(accumulate(comb(m,i)*9**i for i in range(m+1)))
        v = list(accumulate(comb(m,i) for i in range(m+1)))
        assert u[-1]==10**m and v[-1]==2**m
        t = max([-1]+[i for i,x in enumerate(u) if 20*x<=10**m])
        risk = F(u[t],10**m) if t>=0 else F(0)
        power = F(v[t],2**m) if t>=0 else F(0)
        yield m,t,risk,power


def save(name,header,rows):
    with Path(__file__).with_name(name+'.csv').open('w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(header.split())
        out.writerows(rows)


data=[rows(g) for g in product(range(2),repeat=4)]
assert data[3][1:]==[F(1,2),F(9,10),F(9,10),F(9,10)]
assert data[6][1:]==[F(1,2),F(1,2),F(9,10),F(9,10)]
save('maps','g p_z1 relative plus_reset0 plus_reset1',data)
tests=list(budgets())
save('labels','m threshold risk power',tests)
print(next(t for t in tests if t[-1]>=F(19,20)))

# Post-protocol sensitivity: protect both orientations of a useful code.
# Compute probabilities independently by convolution, including original test.
def convolve(row, yes):
    return [(10-yes)*x+yes*y for x,y in zip(row+[0],[0]+row)]

u,v,w=[1],[1],[1]
extra=[]
for m,t,r,p in tests:
    u,v,w=convolve(u,9),convolve(v,5),convolve(w,1)
    assert w==u[::-1]
    assert F(sum(u[:t+1]),10**m)==r and F(sum(v[:t+1]),10**m)==p
    def middle(row,j):
        return F(sum(row[m-j:j+1]),10**m)
    j=max(i for i in range(m+1) if middle(u,i)<=F(1,20))
    assert middle(u,j)==middle(w,j)
    extra.append((m,j,middle(u,j),middle(v,j),F(sum(w[:t+1]),10**m)))
save('orientation','m max_agreement_count risk power original_risk_reversed',extra)
print(next(t for t in extra if t[3]>=F(19,20)))

# Post-review check: flip the physical input before applying g.
def input_row(g):
    counts=defaultdict(Counter)
    matches=True
    for b,k in product(range(2),repeat=2):
        table=tuple(g[2*(b^s)+k] for s in range(2))
        matches &= table[1]==1-table[0]
        counts[table][b]+=9
        counts[table][1-b]+=1
    masses=[F(sum(counts[t].values()),40) for t in product(range(2),repeat=2)]
    score=F(sum(max(c.values(),default=0) for c in counts.values()),40)
    return [''.join(map(str,g)),matches,*masses,score]

inputs=[input_row(g) for g in product(range(2),repeat=4)]
assert sum(x[1] for x in inputs)==4
assert inputs[3][2:-1]==inputs[6][2:-1]
assert all(a[-1]==b[2] for a,b in zip(inputs,data))
save('input','g matches_output_flip p00 p01 p10 p11 accuracy',inputs)
