import csv
import math
import sys
from pathlib import Path
from statistics import mean,median
from itertools import product

BOOKS = ['1342','1661','13951','13846']
ARCH = ['free','tied']


def parse(folder,first):
    seeds = range(first,first+8)
    data = {}
    for seed in seeds:
        with open(folder/f'{seed}.csv') as f:
            rows = list(csv.DictReader(f))
        assert len(rows)==16
        for r in rows:
            step = int(r['step'])
            assert int(r['seed'])==seed
            assert all(0<float(r[b])<math.inf for b in BOOKS+['seconds'])
            if r['mode']=='matrix' and step==256:
                raw,new,energy,cross,gap = [float(r[k]) for k in ('raw','new','energy','cross','gap')]
                assert 0<=gap<1e-6 and min(raw,new,energy)>0
                assert math.isclose(new,raw+2*cross+energy,rel_tol=1e-6)
            data[seed,r['arch'],r['mode'],step] = r
    assert set(data)==set(product(seeds,ARCH,['dense','matrix'],[64,128,192,256]))
    summary = {}
    for arch in ARCH:
        def loss(r):
            return mean(float(r[b]) for b in BOOKS)
        pairs = [(data[s,arch,'dense',256],data[s,arch,'matrix',256]) for s in seeds]
        delta = [loss(a)-loss(b) for a,b in pairs]
        cost = median(float(b['seconds'])/float(a['seconds']) for a,b in pairs)
        gains = [1-float(b['new'])/float(b['raw']) for a,b in pairs]
        wins = sum(d>0 for d in delta)
        reduced = mean(float(b['new'])-float(b['raw']) for a,b in pairs)<0
        print(first,arch,'baseline',mean(loss(a) for a,b in pairs),'gain',mean(delta),
              'wins',wins,'cost',cost,'variance gain',mean(gains),'retain',
              mean(delta)>=.01 and wins>=7 and cost<=1.1 and reduced)
        summary[arch] = (delta,gains)
    return summary


def large(folder):
    with open(folder/'large.csv') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==32
    gains = []
    for start in [8192,16384]:
        part = [r for r in rows if int(r['start'])==start]
        assert {(r['book'],int(r['window'])) for r in part}==set(product(BOOKS,range(4)))
        for r in part:
            assert 0<=float(r['gap'])<1e-7 and 0<float(r['loss'])<math.inf
            assert math.isclose(float(r['new']),float(r['raw'])+float(r['energy'])+
                                2*float(r['cross']),rel_tol=1e-6)
        def avg(k):
            return mean(float(r[k]) for r in part)
        raw = avg('raw')-avg('mean_sq')
        new = avg('new')-avg('new_mean_sq')
        assert min(raw,new,avg('energy'))>0
        print(start,'raw',raw,'new',new,'variance gain',1-new/raw,'oracle coefficient',
              -avg('cross')/avg('energy'))
        gains.append(1-new/raw)
    return gains


def horizon(folder):
    data = {}
    seeds = range(501,509)
    steps = range(64,1025,64)
    for seed in seeds:
        with open(folder/f'{seed}.csv') as f:
            rows = list(csv.DictReader(f))
        assert len(rows)==32
        for r in rows:
            assert r['arch']=='tied' and int(r['seed'])==seed
            assert all(0<float(r[k])<math.inf for k in BOOKS+['seconds'])
            data[seed,r['mode'],int(r['step'])]=r
    assert set(data)==set(product(seeds,['dense','matrix'],steps))
    history = []
    for t in steps:
        def loss(s,m):
            return mean(float(data[s,m,t][b]) for b in BOOKS)
        pairs = [(loss(s,'dense'),loss(s,'matrix')) for s in seeds]
        delta = [a-b for a,b in pairs]
        history.append(delta)
        cost = median(float(data[s,'matrix',t]['seconds'])/float(data[s,'dense',t]['seconds'])
                      for s in seeds)
        if t%256==0:
            print(t,'baseline',mean(a for a,b in pairs),'gain',mean(delta),
                  'wins',sum(x>0 for x in delta),'cost',cost)
    return history


if __name__=='__main__':
    folder = Path(sys.argv[1])
    for first in (301,401):
        parse(folder,first)
    large(folder)
    horizon(folder)
