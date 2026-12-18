"""Audit AB-07 via exact integer binomial tails. Python stdlib only."""
import csv,math,sys
from pathlib import Path
from collections import defaultdict
N=2048
Q=10**6
def tail_lt_alpha(k,p):
    """Pr[Bin(N,p/Q)<=k] < 1/260. All comparisons use integers."""
    q=Q-p
    term=q**N
    total=term
    for i in range(k):
        term=term*((N-i)*p)//((i+1)*q)
        total+=term
    return 260*total<Q**N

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

good=['E2','E3','E3u','E3r','EX']
codes=good+['E1','E4','E3m']
methods=['combined','ridge','nn5','poly_ridge','poly_moment']
data=defaultdict(dict)
ties={}
with (Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name("validation.csv")).open() as f:
    for r in csv.DictReader(f):
        i=int(r['seed'])
        phase=r['phase']
        code=r['code']
        assert phase in ['cal','test'] and code in (good if phase=='cal' else codes)
        t=float(r['tie'])
        assert 0<=t<1 and ties.setdefault(i,t)==t
        group=data[phase,code]
        assert i not in group
        scores={m:(float(r[m]),t) for m in methods}
        assert all(math.isfinite(x) for x,_ in scores.values())
        group[i]=scores
for phase,start,n,cset in [('cal',8300000,1999,good),('test',8310000,N,codes)]:
    for code in cset:
        assert set(data[phase,code])==set(range(start,start+n))

flags={}
for m in methods:
    cut,driver=min((sorted(x[m] for x in data['cal',c].values())[69],c) for c in good)
    for c in codes:
        flags[m,c]={i for i,x in data['test',c].items() if x[m]<cut}
    print(m,driver,cut,[len(flags[m,c]) for c in codes])

for c in good:
    k=len(flags['combined',c])
    bound=upper(k)
    print(c,'FPR upper',bound/Q)
    assert bound*100<6*Q and tail_lt_alpha(k,60000)
a=flags['combined','E3m']
for m in methods[1:]:
    b=flags[m,'E3m']
    u,v=len(a-b),len(b-a)
    lower=Q-upper(N-u)
    cap=upper(v)
    print(m,u,v,'gain',(u-v)/N,'lower',lower/Q,'upper',cap/Q,'gain lower',(lower-cap)/Q)
    assert (lower-cap)*10>Q
