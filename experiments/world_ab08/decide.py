import csv
from scipy.stats import beta
from validate import root,methods

with (root/'validation.csv').open() as stream:
    rows=list(csv.DictReader(stream))
assert len(rows)==16237
blocks={}
for phase,start,n,codes in [('cal',9000000,1999,[1,2,3]),('test',9010000,2048,range(5))]:
    for p in codes:
        batch=[r for r in rows if r['phase']==phase and int(r['p'])==p]
        assert [int(r['seed']) for r in batch]==list(range(start,start+n))
        blocks[phase,p]=batch

def lower(k):
    return beta.ppf(.05/6,k,2049-k) if k else 0


def upper(k):
    return 1-lower(2048-k)


hit={}
for m in methods:
    cut=min(sorted(float(r[m]) for r in blocks['cal',p])[69] for p in (1,2,3))
    for p in range(5):
        hit[m,p]={r['seed'] for r in blocks['test',p] if float(r[m])<cut}
    print(m,cut,*[len(hit[m,p]) for p in range(5)])
fp=[upper(len(hit['clean3',p])) for p in (1,2,3)]
a,b=hit['clean3',0],hit['raw3',0]
gain=lower(len(a-b))-upper(len(b-a))
print('upper FP',fp,'lower power',lower(len(a)))
print('discordances',len(a-b),len(b-a),'lower gain',gain)
print('all pass',bool(max(fp)<.06 and lower(len(a))>.75 and gain>.10))
