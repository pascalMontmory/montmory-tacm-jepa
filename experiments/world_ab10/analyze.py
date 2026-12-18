"""Invert the two tail tests at each fixed and adaptive budget."""
import csv
from collections import defaultdict, Counter
import sys
from pathlib import Path
from scipy.stats import binomtest
from run import sizes,root

dest=Path(sys.argv[1]) if len(sys.argv)>1 else root
samples=defaultdict(dict)
with (dest/'scores.csv').open() as f:
    for row in csv.DictReader(f):
        block=samples[row['phase'],int(row['p']),int(row['n'])]
        seed=int(row['seed'])
        assert seed not in block
        block[seed]={k:float(v) for k,v in row.items() if k!='phase'}
assert len(samples)==36
for (phase,p,n),block in samples.items():
    expected=range(9100000,9100999) if phase=='cal' else range(9200000,9201024)
    assert list(block)==list(expected)


def score(row,method):
    fields={'H3initial':'h1 h2 h3','H3':'h1 h2 h3','H4':'h1 h2 h3 h4',
            'B4':'h1 b2 b3 b4','V4':'hits','seq':'h1 h2 h3 h4'}
    return max(row[k] for k in fields[method].split()),row['tie']


ci=[binomtest(k,1024).proportion_ci(method='wilson') for k in range(1025)]
critical={n:next(k for k in range(1,n//2+1)
                 if binomtest(k,n//2,.7,alternative='greater').pvalue<.05)
          for n in sizes}
with (dest/'thresholds.csv').open('w') as cuts,(dest/'decisions.csv').open('w') as raw,(dest/'summary.csv').open('w') as table:
    a,b,c=[csv.writer(f,lineterminator='\n') for f in (cuts,raw,table)]
    a.writerow(['method','n','tail','null_upper','tie0','useful_lower','tie1','limiting_p'])
    b.writerow(['method','budget','p','seed','used','verdict','reject0','rejectUseful'])
    c.writerow(['method','budget','p','mean_labels','verdict','count','rate','low','high'])
    for method in ('H3initial','H3','H4','B4','V4','seq'):
        thresholds={}
        for n,r in zip(sizes,(10,10,30) if method=='seq' else (50,50,50)):
            if method!='seq' and n==128: continue
            def quantile(p,i):
                return sorted(score(v,method) for v in samples['cal',p,n].values())[i-1]
            upper=quantile(0,1000-r)
            lower,driver=min((quantile(p,r),p) for p in range(1,4 if method=='H3initial' else 5))
            thresholds[n]=upper,lower
            a.writerow([method,n,r,*upper,*lower,driver])
        for budget in ([512] if method=='seq' else [256,512]):
            for p in range(6):
                total=0
                counts=Counter()
                for seed in range(9200000,9201024):
                    for n in (sizes if method=='seq' else [budget]):
                        row=samples['test',p,n][seed]
                        upper,lower=thresholds[n]
                        pair=score(row,method)
                        r0,r1=pair>upper,pair<lower
                        verdict='unsure' if r0==r1 else ('signal' if r0 else 'defect')
                        if verdict!='unsure': break
                    b.writerow([method,budget,p,seed,n,verdict,int(r0),int(r1)])
                    total+=n
                    counts[verdict]+=1
                    if method=='V4' and row['hits']>=critical[n]:
                        counts['certified']+=1
                keys=['signal','defect','unsure']+(['certified'] if method=='V4' else [])
                for v in keys:
                    k=counts[v]
                    c.writerow([method,budget,p,total/1024,v,k,k/1024,*ci[k]])
                print(method,budget,p,round(total/1024,1),*[counts[k] for k in keys])
