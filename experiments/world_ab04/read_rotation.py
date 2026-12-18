import csv
from collections import defaultdict
from pathlib import Path
import sys
from scipy.stats import binomtest
from rotate import names,good,bad

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
records=defaultdict(list)
with (root/'rotated.csv').open() as stream:
    for r in csv.DictReader(stream):
        records[r['phase'],r['frame'],r['code']].append(r)
assert sum(map(len,records.values()))==10360
with (root/'rotation_summary.csv').open('w',newline='') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['frame','method','code','cut','tie_cut','count','rate','lo','hi'])
    for frame in ('original','rotated'):
        for method in names:
            def scores(phase,c):
                batch=records[phase,frame,c]
                assert len(batch)==(399 if phase=='cal' else 512)
                return sorted((float(r[method]),float(r['tie'])) for r in batch)
            threshold=min(scores('cal',c)[19] for c in good)
            counts=[]
            for c in good+bad:
                k=sum(score<threshold for score in scores('test',c))
                ci=binomtest(k,512).proportion_ci(method='wilson')
                writer.writerow([frame,method,c,*threshold,k,k/512,*ci])
                counts.append(k)
            print(frame,method,*counts)
