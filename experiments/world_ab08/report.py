from pathlib import Path
import csv
import numpy as np
from scipy.stats import binomtest
from run import names

root=Path(__file__).parent
records=np.genfromtxt(root/'scores.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
ci=[binomtest(k,1024).proportion_ci(method='wilson') for k in range(1025)]
with (root/'summary.csv').open('w') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['n','family','method','p','cut','alerts','rate','lo','hi','mean'])
    for n in (128,256):
        data={}
        for phase,start,k in [('cal',8800000,999),('test',8900000,1024)]:
            for p in range(5):
                rows=records[(records['phase']==phase)&(records['n']==n)&(records['p']==p)]
                assert np.array_equal(rows['seed'],np.arange(start,start+k))
                data[phase,p]=rows
        for family in ('12','3','123'):
            for m in names:
                cut=min(np.sort(data['cal',int(c)][m])[49] for c in family)
                counts=[]
                for p in range(5):
                    a=data['test',p][m]
                    k=int((a<cut).sum())
                    counts.append(k)
                    writer.writerow([n,family,m,p,cut,k,k/1024,*ci[k],a.mean()])
                print(n,family,m,*counts)
