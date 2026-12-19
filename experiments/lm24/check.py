import csv
import math
import sys
from itertools import product
from statistics import mean,median

BOOKS = ['1342','1661','13951','13846']
SEEDS = [1101,1102,1201,1202]


def check(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    data = {}
    for r in rows:
        seed,step = int(r['seed']),int(r['step'])
        assert all(0<float(r[b])<math.inf for b in BOOKS)
        assert int(r['offset'])==(24576 if seed<1200 else 30720)
        r['loss'] = mean(float(r[b]) for b in BOOKS)
        data[seed,r['mode'],step] = r
    assert len(rows)==len(data) and set(data)==set(product(SEEDS,['dense','corrected'],[0,6,12]))
    gains,ratios = [],[]
    for seed in SEEDS:
        init = data[seed,'dense',0]
        for mode in ('dense','corrected'):
            a,b,c = (data[seed,mode,i] for i in [0,6,12])
            assert all(a[k]==init[k] for k in BOOKS)
            assert 0==float(a['seconds'])<float(b['seconds'])<float(c['seconds'])<math.inf
            assert 0<float(b['first_change'])==float(c['first_change'])<math.inf
        for t in (6,12):
            d,c = (data[seed,m,t] for m in ['dense','corrected'])
            gap = d['loss']-c['loss']
            print(seed,t,'initial, dense, corrected, gain',init['loss'],d['loss'],c['loss'],gap)
            if t==12:
                gains.append(gap)
                ratios.append(float(c['seconds'])/float(d['seconds']))
    print('panel gains',mean(gains[:2]),mean(gains[2:]),'wins',sum(g>0 for g in gains),
          'time ratio',median(ratios),'retain',min(mean(gains[:2]),mean(gains[2:]))>=.001
          and sum(g>0 for g in gains)>=3 and median(ratios)<=1.10)
    return data


if __name__=='__main__':
    check(sys.argv[1])
