"""Recompute MT-08 decisions without NumPy or PyTorch."""
import csv
from pathlib import Path
from statistics import mean,median
import sys
import math

BOOKS = ('1342','13846','13951','1661')
METHODS = ('spectral','random','trigram','plain')
STEPS = (0,32,128,512)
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
            for field in ('bits','pairs','targets','params'):
                assert r[field]==again[key][field],(key,field)
        print('Reproduced all 192 losses.')
    reference = {}
    sizes = {}
    for b in BOOKS:
        with (Path(__file__).resolve().parents[1]/'mt07/results'/(b+'.csv')).open() as f:
            old = [r for r in csv.DictReader(f) if r['method']=='transformer']
        assert len(old)==3
        sizes[b] = int(old[0]['targets'])
        reference[b] = mean(float(r['bits']) for r in old)/sizes[b]
        pairs = int(rows[b,70,'spectral',0]['pairs'])
        for s in SEEDS:
            for m in METHODS:
                last = 0
                for t in STEPS:
                    row = rows[b,s,m,t]
                    assert int(row['targets'])==sizes[b]
                    assert int(row['pairs'])==(0 if m=='plain' else pairs)
                    assert int(row['params'])==45424+(0 if m=='plain' else (pairs+1)*256)
                    assert float(row['fit_cpu'])>last and float(row['eval_cpu'])>0
                    last = float(row['fit_cpu'])
                    assert math.isfinite(float(row['bits'])) and float(row['bits'])>0
    def loss(b,m,t,s):
        return float(rows[b,s,m,t]['bits'])/sizes[b]
    def average(b,m,t):
        return mean(loss(b,m,t,s) for s in SEEDS)
    def weighted(scores):
        return sum(scores[b]*sizes[b] for b in BOOKS)/sum(sizes.values())
    print('MT07',weighted(reference),reference)
    for t in STEPS:
        for m in METHODS:
            scores = {b:average(b,m,t) for b in BOOKS}
            cpu = [float(rows[b,s,m,t]['fit_cpu']) for b in BOOKS for s in SEEDS]
            print(t,m,*(round(v,5) for v in scores.values()),'weighted',round(weighted(scores),6),
                  'CPU median/max',round(median(cpu),4),round(max(cpu),4))
        for m in ('random','trigram','plain'):
            print('spectral vs',m,'paired wins',sum(loss(b,'spectral',t,s)<loss(b,m,t,s)
                                                     for b in BOOKS for s in SEEDS))
        print('spectral vs MT07',sum(average(b,'spectral',t)<reference[b] for b in BOOKS),
              'vs own initial',sum(average(b,'spectral',t)<average(b,'spectral',0) for b in BOOKS))
    print('primary',all(average(b,'spectral',128)<min(average(b,'random',128),reference[b])
                        for b in BOOKS))


if __name__ == '__main__':
    report(*map(Path,sys.argv[1:]))
