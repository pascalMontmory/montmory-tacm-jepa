import csv
import math
import sys
from itertools import product
from pathlib import Path
from statistics import mean

with open(Path(__file__).resolve().parents[1]/'lm11/results.csv') as f:
    ref = {(x['book'],x['head'],x['eps']):x for x in csv.DictReader(f) if x['size']=='16'}
with open(sys.argv[1]) as f:
    rows = list(csv.DictReader(f))
books = ['1342','1661','13951','13846']
methods = ['channels','pca']
ranks = [8,16,32,48]
budgets = ['0.01','0.05']
data = {}
for row in rows:
    b,h,m,r,e = (row[k] for k in ('book','head','method','rank','eps'))
    data[b,h,m,int(r),e] = row
    assert all(math.isfinite(float(x)) for k,x in row.items() if k!='method')
    n = int(row['removed'])
    assert n%16==0 and 0<=n<=int(ref[b,h,e]['anchor'])
    assert float(row['mean_margin'])>=float(row['min_margin'])>=-1e-10
    assert 0<=float(row['max_mass'])<=float(e)+1e-10 and float(row['min_slack'])>=-1e-10
    assert float(row['relative_l2'])>=0
    if n==0:
        assert float(row['relative_l2'])==float(row['max_mass'])==0
heads = list(map(str,range(9)))
assert len(rows)==len(data) and set(data)==set(product(books,heads,methods,ranks,budgets))
print('eps method rank | mean gap | removed % | net (no prep / with prep) % | worst relative L2 %')
for e,m,r in product(budgets,methods,ranks):
    group = [data[b,h,m,r,e] for b,h in product(books,heads)]
    visible = 9*sum(range(385,513))
    partial = 9*128*352*(r+1)
    prep = 9*128*64 + (9*128+3*352)*64*r*(m=='pca')
    gross = [100*sum(int(data[b,h,m,r,e]['removed']) for h in heads)/visible for b in books]
    net = [g-100*(partial+prep)/(64*visible) for g in gross]
    print(e,m,r,*(round(x,4) for x in (mean(float(x['mean_margin']) for x in group),
        mean(gross),mean(gross)-100*partial/(64*visible),mean(net),
        100*max(float(x['relative_l2']) for x in group))))
    if e=='0.01':
        print('  by book',*[round(g,2) for g in gross],'retain',min(net)>=10)
    # Post hoc best-case reuse: pay the remaining dimensions only for kept keys.
    reuse = [g*(64-r)/64-100*(9*128*352)/(64*visible) for g in gross]
    print('  optimistic reuse %', round(mean(reuse),4), 'best book',round(max(reuse),4))
