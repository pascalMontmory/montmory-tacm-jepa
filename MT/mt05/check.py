"""Recompute exact-set success and class-specific rates with standard Python."""
import csv
from collections import Counter
import sys


def report(path):
    rows = {}
    with open(path) as f:
        for record in csv.DictReader(f):
            method = record.pop('method')
            r = {key:int(value) for key,value in record.items()}
            key = r['depth'],method,r['seed']
            assert key not in rows
            rows[key] = r
            d = r['depth']
            assert r['words']==2**(2*d+2)-1 + 2*(2**(d+1)-1)**2
            assert 0<=r['both']<=r['sensitive']<=256
            assert 2*r['both']<=r['pair_hits']<=512-r['sensitive']+r['both']
            assert 0<=r['tp']<=r['positive']<=1024
            assert 0<=r['tn']<=1024-r['positive']
            assert r['tp']+r['tn']==r['long_hits']
            if method in ('negative','merged'):
                assert not r['both']
            if method=='negative':
                assert not r['tp'] and r['tn']==1024-r['positive']
            if method=='spectral' and d==4:
                assert r['rank']==5 and r['pair_hits']+r['long_hits']==1536
                assert r['alt_hits']==1536-r['disagreements']
    print('depth method perfect pair% sensitive% long% TPR% TNR% alternative% ranks')
    for d in (2,3,4):
        for method in ('spectral','merged','cap3','negative'):
            group = [rows.pop((d,method,i)) for i in range(5100,5200)]
            def total(key):
                return sum(r[key] for r in group)
            perfect = sum(r['pair_hits']+r['long_hits']==1536 for r in group)
            ratios = [(total('pair_hits'),51200),(total('both'),total('sensitive')),
                      (total('long_hits'),102400),(total('tp'),total('positive')),
                      (total('tn'),102400-total('positive')),(total('alt_hits'),153600)]
            print(d,method,perfect,*(round(100*x/y,2) for x,y in ratios),
                  dict(Counter(r['rank'] for r in group)))
            if method=='spectral':
                print('sensitive pairs',total('sensitive'),'rank-five failures',
                      sum(r['rank']==5 and r['pair_hits']+r['long_hits']<1536 for r in group))
    assert not rows


if __name__ == '__main__':
    report(sys.argv[1])
