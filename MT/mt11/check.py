"""Recompute paired scores, effective coverage and routing from the archived CSVs."""
import csv
from pathlib import Path
import math
import sys

BOOKS = ('1342','13846','13951','1661','tacm-lm01','lm02-fr','lm06-alice','lm06-verne')
METHODS = ('spectral_local','spectral_global','frequency_local','frequency_global','bytes_local','hard')
SOURCES = ('five','b6','b8','b12','b16','chars','prefix','word','phrase')
EPS = 1e-12


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def report(folder):
    blocks,loss,size = {},{},{}
    weights = dict.fromkeys(SOURCES,0.)
    dominant = dict.fromkeys(SOURCES,0)
    for book in BOOKS:
        b = read(folder/(book+'-blocks.csv'))
        w = read(folder/(book+'-weights.csv'))
        assert {r['model'] for r in b}=={r['model'] for r in w}==set(METHODS)
        for method in METHODS:
            parts = [r for r in b if r['model']==method]
            total = sum(int(r['targets']) for r in parts)
            assert total==size.setdefault(book,total)
            for i,r in enumerate(parts):
                assert int(r['offset'])==1024*i and int(r['targets'])==min(1024,total-1024*i)
            a = blocks[book,method] = [float(r['bits']) for r in parts]
            assert all(math.isfinite(x) and x>=0 for x in a)
            loss[book,method] = math.fsum(a)/total
            g = [r for r in w if r['model']==method]
            n = 1 if method.endswith('global') else (5 if method=='bytes_local' else 60)
            assert [int(r['group']) for r in g]==list(range(n))
            assert sum(int(r['positions']) for r in g)==total
            for r in g:
                p = [float(r[k]) for k in SOURCES]
                assert min(p)>=0 and abs(sum(p)-1)<EPS
                if method=='spectral_local':
                    count = int(r['positions'])
                    for k,v in zip(SOURCES,p):
                        weights[k] += count*v
                    dominant[SOURCES[p.index(max(p))]] += count
                if method=='hard':
                    assert max(p)==1
        print(book,total,*(round(loss[book,m],7) for m in METHODS))
    for group in (BOOKS[:4],BOOKS[4:],BOOKS):
        count = sum(size[k] for k in group)
        print(count,*(round(sum(size[k]*loss[k,m] for k in group)/count,8) for m in METHODS))
    a = METHODS[0]
    for m in METHODS[1:]:
        delta = [loss[k,m]-loss[k,a] for k in BOOKS]
        d = [v-u for k in BOOKS for u,v in zip(blocks[k,a],blocks[k,m])]
        wins = sum(x>EPS for x in delta)
        print('vs',m,'book wins/ties',wins,sum(abs(x)<=EPS for x in delta),
              'blocks wins/ties/total',sum(x>1e-9 for x in d),sum(abs(x)<=1e-9 for x in d),len(d),
              'bits saved',round(math.fsum(d),3),'criterion',wins>=7 and math.fsum(d)>0)
    assert sum(dominant.values())==sum(size.values())
    for k in SOURCES:
        print(k,round(100*weights[k]/sum(size.values()),3),round(100*dominant[k]/sum(size.values()),3))


if __name__ == '__main__':
    report(Path(sys.argv[1]))
