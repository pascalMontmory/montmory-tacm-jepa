import csv
from collections import defaultdict
from pathlib import Path
import sys
from scipy.stats import beta, binomtest
from run import good,bad,names

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
sets=defaultdict(lambda:defaultdict(list))
with (root/'scores.csv').open() as stream:
    for r in csv.DictReader(stream):
        key=int(r['n']),int(r['dim']),float(r['sigma'])
        sets[key][r['phase'],r['code']].append(r)
assert len(sets)==8
ci=[binomtest(i,512).proportion_ci(method='wilson') for i in range(513)]
with (root/'summary.csv').open('w',newline='') as stream:
    out=csv.writer(stream,lineterminator='\n')
    out.writerow(['n','dim','sigma','method','code','cut','tie_cut','count','rate','lo','hi'])
    for key,groups in sorted(sets.items()):
        h=key[0]//2
        critical=next(i for i in range(1,h+1) if beta.ppf(.05,i,h-i+1)>.70)
        for (phase,code),records in groups.items():
            first,n=(8100000,399) if phase=='cal' else (8200000,512)
            assert [int(r['seed']) for r in records]==list(range(first,first+n))
        for m in (*names,'certified'):
            def score(r):
                return float(r[m]),float(r['tie'])
            if m!='certified':
                cut,tie=min(sorted(map(score,groups['cal',c]))[19] for c in good)
            else:
                cut,tie=critical,''
            counts=[]
            for c in (*good,*bad):
                rows=groups['test',c]
                if m=='certified':
                    k=sum(int(r['heldout_hits'])>=critical for r in rows)
                else:
                    k=sum(score(r)<(cut,tie) for r in rows)
                out.writerow([*key,m,c,cut,tie,k,k/512,*ci[k]])
                counts.append(k)
            print(*key,m,*counts)
