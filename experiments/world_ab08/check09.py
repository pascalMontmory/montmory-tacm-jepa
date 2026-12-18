"""Audit AB-09 via exact integer binomial tails. Python stdlib only."""
import csv,math,sys
from pathlib import Path
from collections import defaultdict
N=2048
Q=10**6
def tail_lt_alpha(k,p):
    """Pr[Bin(N,p/Q)<=k] < 1/120. All comparisons use integers."""
    q=Q-p
    term=q**N
    total=term
    for i in range(k):
        term=term*((N-i)*p)//((i+1)*q)
        total+=term
    return 120*total<Q**N

def upper(k):
    # Conservative root rounded to a grid of 1e-6.
    if k==N:
        return Q
    lo,hi=0,Q
    while hi-lo>1:
        m=(lo+hi)//2
        if tail_lt_alpha(k,m):
            hi=m
        else:
            lo=m
    assert tail_lt_alpha(k,hi) and not tail_lt_alpha(k,lo)
    return hi

from itertools import product
from statistics import mean
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
# Check the trace subtraction using two integer tensors scaled by d+2.
def tensor(x):
    r=sum(a*a for a in x)
    return [18*x[i]*x[j]*x[k]-r*(x[i]*(j==k)+x[j]*(i==k)+x[k]*(i==j))
            for i,j,k in product(range(16),repeat=3)]
def dot(x,y):
    return sum(a*b for a,b in zip(x,y))
x=list(range(-3,13))
y=[(i*i+1)%7-5 for i in x]
g=dot(x,y)
assert dot(tensor(x),tensor(y))==324*g**3-54*g*dot(x,x)*dot(y,y)
for p in range(1,5):
    rows=list(product((-1,1),repeat=4))
    for k in range(1,p+1):
        sq=sum(sum(math.prod(r[:p])*math.prod(r[i] for i in ix) for r in rows)**2
               for ix in product(range(4),repeat=k))
        assert sq==(0 if k<p else 256*math.factorial(p))

def read(name):
    with (root/name).open() as f:
        yield from csv.DictReader(f)

pilot=defaultdict(list)
for r in read('scores.csv'):
    v=[float(r[m]) for m in ['u1','u2','u3','h3']]
    a,b,c,h=v
    assert float(r['old'])==max(a,b/8)
    assert float(r['raw3'])==max(a,b/8,c/48)
    assert float(r['clean3'])==max(a,b/8,h/48)
    for m in list(r)[4:]:
        pilot[r['n'],r['phase'],r['p'],m].append(float(r[m]))
checked=set()
for r in read('summary.csv'):
    n,f,m,p=(r[q] for q in ('n','family','method','p'))
    c=min(sorted(pilot[n,'cal',t,m])[49] for t in f)
    test=pilot[n,'test',p,m]
    k=sum(v<c for v in test)
    assert c==float(r['cut']) and len(test)==1024 and k==int(r['alerts']) and k/1024==float(r['rate'])
    assert math.isclose(mean(test),float(r['mean']),abs_tol=1e-12)
    checked.add((n,f,m,p))
assert len(checked)==270
print('AB-08 summaries:',len(checked))

data=defaultdict(dict)
methods='clean3 raw3 old rbf poly'.split()
for r in read('validation.csv'):
    phase=r['phase']
    p=int(r['p'])
    i=int(r['seed'])
    assert phase in ['cal','test'] and p in (range(1,4) if phase=='cal' else range(5))
    d=data[phase,p]
    assert i not in d
    d[i]={m:float(r[m]) for m in methods}
    assert all(map(math.isfinite,d[i].values()))
    assert d[i]['old']<=min(d[i]['raw3'],d[i]['clean3'])
for phase,start,n,codes in [('cal',9000000,1999,range(1,4)),('test',9010000,N,range(5))]:
    for p in codes:
        assert set(data[phase,p])==set(range(start,start+n))
flags={}
for m in methods:
    cut,driver=min((sorted(x[m] for x in data['cal',p].values())[69],p) for p in range(1,4))
    for p in range(5):
        flags[m,p]={i for i,x in data['test',p].items() if x[m]<cut}
    print(m,driver,cut,[len(flags[m,p]) for p in range(5)])
caps=[upper(len(flags['clean3',p])) for p in (1,2,3)]
a,b=flags['clean3',0],flags['raw3',0]
acc=Q-upper(N-len(a))
u,v=len(a-b),len(b-a)
l,h=Q-upper(N-u),upper(v)
print('FPR upper:',[x/Q for x in caps],'Detection lower:',acc/Q)
print('Discordant:',u,v,'bounds:',l/Q,h/Q,'gain:',(u-v)/N,'lower:',(l-h)/Q)
print('Pass:',max(caps)<60000 and acc>750000 and l-h>100000)
