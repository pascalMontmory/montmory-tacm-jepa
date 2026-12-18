import csv
from collections import defaultdict
from scipy.stats import beta
from validate import root,methods,useful,bad

rows=defaultdict(dict)
with (root/'validation.csv').open() as stream:
    for row in csv.DictReader(stream):
        g=rows[row['phase'],row['code']]
        seed=int(row['seed'])
        assert seed not in g
        g[seed]=row
for phase,start,n,codes in [('cal',8300000,1999,useful),('test',8310000,2048,useful+bad)]:
    for c in codes:
        assert set(rows[phase,c])==set(range(start,start+n))
alpha=.05/13
def lower(k):
    return beta.ppf(alpha,k,2049-k) if k else 0
def upper(k):
    return beta.ppf(1-alpha,k+1,2048-k) if k<2048 else 1

flags={}
passed=True
for m in methods:
    def score(row):
        return float(row[m]),float(row['tie'])
    threshold=min(sorted(map(score,rows['cal',c].values()))[69] for c in useful)
    print(m,'threshold',threshold)
    for c in useful+bad:
        hits={seed for seed,r in rows['test',c].items() if score(r)<threshold}
        flags[m,c]=hits
        k=len(hits)
        print(c,k,k/2048)
        if c in useful and m=='combined':
            print('upper FPR',upper(k))
            passed &= upper(k)<.06
x=flags['combined','E3m']
for m in methods[1:]:
    y=flags[m,'E3m']
    a,b=len(x-y),len(y-x)
    bound=lower(a)-upper(b)
    print(m,'discordances',a,b,'difference',(a-b)/2048,'lower',bound)
    passed &= bound>.1
print('ALL GATES PASS',bool(passed))
