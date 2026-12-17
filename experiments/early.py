import csv
from collections import defaultdict

def rows(file):
    with open('results/'+file+'.csv') as stream:
        yield from csv.DictReader(stream)

threshold={r['method']:float(r['threshold']) for r in rows('alarms') if r['family']=='null'}
alerts=defaultdict(set)
with open('results/early.csv','w') as stream:
    out=csv.writer(stream)
    out.writerow(['method','family',*range(10)])
    for m in threshold:
        for f in ('ramp','null'):
            for i in range(10):
                alerts[m,f,i]=len({r['seed'] for r in rows('trajectory') if r['family']==f and
                                     int(r['step'])<=i and float(r[m])>threshold[m]})
            out.writerow([m,f,*[alerts[m,f,i] for i in range(10)]])
