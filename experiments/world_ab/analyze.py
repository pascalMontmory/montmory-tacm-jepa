import csv
from pathlib import Path
import numpy as np
from scipy.stats import binomtest

base=Path(__file__).parent
with (base/'raw.csv').open() as stream:
    rows=list(csv.DictReader(stream))
assert len(rows)==399+256*6
metrics=list(rows[0])[3:]
def matrix(k):
    subset=[r for r in rows if (r['phase']=='cal' if k=='cal' else r['phase']=='test' and r['encoder']==k)]
    start=7100000 if k=='cal' else 7200000
    assert [int(r['seed']) for r in subset]==list(range(start,start+(399 if k=='cal' else 256)))
    return np.array([[float(r[m]) for m in metrics] for r in subset])
cuts=np.sort(matrix('cal'),axis=0)[379]
idx=np.random.default_rng(7300000).integers(256,size=(10000,256))
with (base/'summary.csv').open('w') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(['encoder','metric','estimate','low','high','threshold'])
    for k in ['E1','E2','E3','E3u','E4','E3r','E3-E1','E3u-E1']:
        data=matrix(k.split('-')[0])
        if '-' in k:
            data-=matrix('E1')
        for i,m in enumerate(metrics):
            x=data[:,i]
            if i<5:
                lo,hi=np.quantile(x[idx].mean(1),[.025,.975])
                w.writerow([k,m,x.mean(),lo,hi,''])
            elif '-' not in k:
                hits=int((x>cuts[i]).sum())
                lo,hi=binomtest(hits,256).proportion_ci(method='wilson')
                w.writerow([k,m,hits/256,lo,hi,cuts[i]])
        print(k, np.round(data[:,:5].mean(0),5),np.sum(data[:,5:]>cuts[5:],axis=0) if '-' not in k else '')
