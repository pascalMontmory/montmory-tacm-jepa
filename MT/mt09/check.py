"""Recompute the four-book comparisons and optionally validate a second run."""
import csv
from pathlib import Path
from statistics import mean,median
import sys
import math

BOOKS = ('1342','13846','13951','1661')
METHODS = ('spectral','frequency','global','single')
STEPS = (128,512)
SEEDS = (70,71,72)


def load(folder):
    data = {}
    for book in BOOKS:
        with (folder/(book+'.csv')).open() as f:
            for row in csv.DictReader(f):
                key = book,int(row['seed']),row['method'],int(row['step'])
                assert key not in data and row['book']==book
                data[key] = row
    assert set(data)=={(b,s,m,t) for b in BOOKS for s in SEEDS for m in METHODS for t in STEPS}
    return data


def report(folder,repeat=None):
    rows = load(folder)
    if repeat:
        again = load(repeat)
        for key,r in rows.items():
            for field in ('bits','weight_mean','weight_std','targets','params','buffer_bytes'):
                assert r[field]==again[key][field],(key,field)
        print('Reproduced all 96 losses and gate statistics.')
    ref = {}
    sizes = {}
    for b in BOOKS:
        with (Path(__file__).resolve().parents[1]/'mt08/results'/(b+'.csv')).open() as f:
            old = [r for r in csv.DictReader(f) if r['method']=='trigram' and int(r['step'])==512]
        assert len(old)==3
        sizes[b] = int(old[0]['targets'])
        ref[b] = mean(float(r['bits']) for r in old)/sizes[b]
        storage = 65536*8+2*256*4*(int(old[0]['pairs'])+1)
        for s in SEEDS:
            for m in METHODS:
                last = 0
                for t in STEPS:
                    row = rows[b,s,m,t]
                    assert int(row['targets'])==sizes[b]
                    assert int(row['buffer_bytes'])==storage and int(row['params'])==45473
                    assert float(row['fit_cpu'])>last and float(row['eval_cpu'])>0
                    last = float(row['fit_cpu'])
                    assert math.isfinite(float(row['bits'])) and float(row['bits'])>0
                    w,sd = float(row['weight_mean']),float(row['weight_std'])
                    assert 0<=w<=1 and 0<=sd<=.5
                    assert (sd==0)==(m in ('single','global'))
                    if m=='single':
                        assert w==.5
    def loss(b,m,t,s):
        return float(rows[b,s,m,t]['bits'])/sizes[b]
    def average(b,m,t):
        return mean(loss(b,m,t,s) for s in SEEDS)
    def weighted(scores):
        return sum(scores[b]*sizes[b] for b in BOOKS)/sum(sizes.values())
    print('MT08 trigram',weighted(ref),ref)
    for t in STEPS:
        for m in METHODS:
            scores = {b:average(b,m,t) for b in BOOKS}
            runs = [rows[b,s,m,t] for b in BOOKS for s in SEEDS]
            cpu = [float(r['fit_cpu']) for r in runs]
            print(t,m,*(round(v,6) for v in scores.values()),'weighted',round(weighted(scores),6),
                  'CPU median/max',round(median(cpu),4),round(max(cpu),4),
                  'mean w, mean sd',*(round(mean(float(r[k]) for r in runs),5)
                                       for k in ('weight_mean','weight_std')))
        for m in METHODS[1:]:
            delta = [loss(b,'spectral',t,s)-loss(b,m,t,s) for b in BOOKS for s in SEEDS]
            print('spectral vs',m,'paired wins',sum(v<0 for v in delta),'book wins',
                  sum(average(b,'spectral',t)<average(b,m,t) for b in BOOKS),
                  'delta range',min(delta),max(delta))
    print('primary',all(average(b,'spectral',512)<min(average(b,m,512) for m in ('frequency','single'))
                        for b in BOOKS))


if __name__ == '__main__':
    report(*map(Path,sys.argv[1:]))
