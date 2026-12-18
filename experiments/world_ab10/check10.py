#!/usr/bin/env python3
"""Read AB-10 CSVs from the script's directory, or pass their directory as argument."""
import csv,math,sys
from collections import Counter,defaultdict
from pathlib import Path
from statistics import NormalDist
from bisect import bisect_left,bisect_right
from fractions import Fraction as F

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
def read(name):
    with (root/(name+'.csv')).open() as f:
        yield from csv.DictReader(f)

# Harmonicity in x of g^4 - a g^2 v + b v^2, v = ||x||² ||z||².
assert 12-(2*16+8)*F(3,10)==0 and -2*F(3,10)+4*(16+2)*F(1,120)==0

sizes=(128,256,512)
codes=range(6)
cal=range(9100000,9100999)
test=range(9200000,9201024)
samples={}
ties={}
for r in read('scores'):
    i,n,p=map(int,(r['seed'],r['n'],r['p']))
    assert r['phase'] in ('cal','test') and i in (cal if r['phase']=='cal' else test)
    assert n in sizes and p in codes and (i,n,p) not in samples
    v={k:float(x) for k,x in r.items() if k!='phase'}
    assert all(map(math.isfinite,v.values()))
    assert v['tie']==ties.setdefault((i,n),v['tie']) and 0<=v['tie']<1
    assert 0<=v['hits']<=n//2 and v['hits'].is_integer()
    samples[i,n,p]=v
assert len(samples)==2023*18

# Exact one-sided test at p=7/10, computed with integer probabilities.
cert={}
for n in (256,512):
    m=n//2
    tail=0
    for j in range(m,-1,-1):
        tail+=math.comb(m,j)*7**j*3**(m-j)
        if 20*tail>=10**m:
            cert[n]=j+1
            break

fields={'H3initial':'h1 h2 h3','H3':'h1 h2 h3','B4':'h1 b2 b3 b4',
        'H4':'h1 h2 h3 h4','seq':'h1 h2 h3 h4','V4':'hits'}
def score(i,n,p,m):
    r=samples[i,n,p]
    return (max(r[k] for k in fields[m].split()),r['tie'])

cuts={}
dec={}
summary={}
for m in fields:
    steps=sizes if m=='seq' else sizes[1:]
    ref=range(1,4 if m=='H3initial' else 5)
    ranks={}
    for n in steps:
        k=({128:10,256:10,512:30}[n] if m=='seq' else 50)
        ranks[n]={p:sorted(score(i,n,p,m) for i in cal) for p in (0,*ref)}
        low,driver=min((ranks[n][p][k-1],p) for p in ref)
        cuts[m,n]=(k,*ranks[n][0][-k],*low,driver)
    for budget in ([512] if m=='seq' else [256,512]):
        for p in codes:
            total=0
            cnt=Counter()
            for i in test:
                for n in (steps if m=='seq' else [budget]):
                    s=score(i,n,p,m)
                    k=cuts[m,n][0]
                    # Direct empirical ranks in each calibration group.
                    reject0=len(cal)-bisect_left(ranks[n][0],s)<k
                    reject1=all(bisect_right(ranks[n][q],s)<k for q in ref)
                    outcome={(True,False):'signal',(False,True):'defect'}.get((reject0,reject1),'unsure')
                    if outcome!='unsure':
                        break
                dec[m,budget,p,i]=(n,outcome,int(reject0),int(reject1))
                total+=n
                cnt[outcome]+=1
                if m=='V4' and samples[i,n,p]['hits']>=cert[n]:
                    cnt['certified']+=1
            for v in ['signal','defect','unsure']+(['certified'] if m=='V4' else []):
                summary[m,budget,p,v]=(cnt[v],total/1024)
            if m in ('H4','seq') and budget==512:
                print(m,p,total/1024,*(cnt[v] for v in ['signal','defect','unsure']))
print('thresholds, decisions, summaries:',len(cuts),len(dec),len(summary))
for r in read('thresholds'):
    assert cuts.pop((r['method'],int(r['n'])))==tuple(map(float,list(r.values())[2:]))
for r in read('decisions'):
    key=(r['method'],int(r['budget']),int(r['p']),int(r['seed']))
    assert dec.pop(key)==(int(r['used']),r['verdict'],int(r['reject0']),int(r['rejectUseful']))
z=NormalDist().inv_cdf(.975)
for r in read('summary'):
    k,avg=summary.pop((r['method'],int(r['budget']),int(r['p']),r['verdict']))
    rate=k/1024
    assert int(r['count'])==k and float(r['mean_labels'])==avg and float(r['rate'])==rate
    diff=z*math.sqrt(k*(1-rate)+z*z/4)
    for col,d in [('low',-diff),('high',diff)]:
        assert abs(float(r[col])-(k+z*z/2+d)/(1024+z*z))<1e-12
assert not cuts and not dec and not summary
print('Verified all tables')
