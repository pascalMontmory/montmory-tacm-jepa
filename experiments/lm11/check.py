import csv
import math
import sys
from itertools import product
from statistics import median


def read(path, cols, fields):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    data = {}
    for r in rows:
        key = tuple(r[c] for c in cols)
        assert all(math.isfinite(float(x)) for x in r.values())
        assert float(r['min_slack']) >= -1e-10 and float(r['max_error']) >= 0
        data[key] = r
    assert len(data)==len(rows) and set(data)==set(product(*fields))
    return data


books = ['1342','1661','13951','13846']
heads = list(map(str,range(9)))
sizes, budgets = ['16','32'], ['0.01','0.05']
data = read(sys.argv[1],['book','size','eps','head'],[books,sizes,budgets,heads])
control = read(sys.argv[2],['book','head'],[books,heads])
for (book,size,eps,h),r in data.items():
    n = int(size)
    assert int(r['visible'])==sum(range(385,513))
    assert int(r['cost'])==2*128*(352//n)
    assert 0<=float(r['max_mass'])<=float(eps)+1e-10
    s,a,o = (int(r[k]) for k in ('screen','anchor','oracle'))
    assert 0<=s<=a<=o<=128*352 and s%n==a%n==o%n==0
    if not s:
        assert float(r['max_mass'])==float(r['max_error'])==0
    if size=='16' and eps=='0.01':
        c = control[book,h]
        assert int(c['oracle'])==o and 0<=float(c['max_mass'])<=.01+1e-10
        assert float(c['relative_l2'])>=0
for size,eps in product(sizes,budgets):
    nets = []
    for book in books+['all']:
        rows = [r for (b,n,e,h),r in data.items() if n==size and e==eps and book in (b,'all')]
        def total(k):
            return sum(int(r[k]) for r in rows)
        net = (total('screen')-total('cost'))/total('visible')
        nets.append(net)
        print(size,eps,book,*(round(100*total(k)/total('visible'),3)
              for k in ('screen','anchor','oracle')),round(100*net,3))
    if eps=='0.01':
        print('retain',min(nets[:-1])>=.10)
rel = [float(c['relative_l2']) for c in control.values()]
print('oracle head relative L2 min, median, max',min(rel),median(rel),max(rel))
