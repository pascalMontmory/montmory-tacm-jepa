"""Recompute the reported metrics, optionally comparing a fixed-step replay."""
import csv
import math
from pathlib import Path
from statistics import mean,median
import sys


BOOKS = ('1342','13846','13951','1661')
METHODS = ('spectral','transformer','jepa')


def load(folder):
    rows = {}
    for book in BOOKS:
        with (folder/(book+'.csv')).open() as f:
            for r in csv.DictReader(f):
                key = book,r['method'],int(r['seed'])
                assert r['book']==book and key not in rows
                rows[key] = r
    return rows


def report(folder,repeat=None):
    rows = load(folder)
    if repeat:
        again = load(repeat)
        assert rows.keys()==again.keys()
        for key,r in rows.items():
            for col in ('steps','train','targets','parameters','bits'):
                assert r[col]==again[key][col], (key,col)
        print('Fixed-step CPU replay matched all 28 entries.')
    with (Path(__file__).resolve().parents[1]/'mt06/results/test.csv').open() as f:
        ref = {(r['book'][:-4],r['method']):r for r in csv.DictReader(f)}
    assert len(rows)==28
    total = {m:0. for m in (*METHODS,'tri','five')}
    count = 0
    wins = [0,0]
    for book in BOOKS:
        base = ref[book,'spectral']
        n = int(base['bytes'])
        count += n
        scores = {}
        for m in METHODS:
            runs = [rows[book,m,i] for i in ((-1,) if m=='spectral' else (70,71,72))]
            for r in runs:
                assert r['targets']==base['bytes'] and r['train']==base['train']
                assert int(r['steps'])>0 and 0<float(r['cpu'])<=8
                assert float(r['eval_cpu'])>0 and int(r['parameters'])>0
                assert math.isfinite(float(r['bits'])) and float(r['bits'])>0
            values = [float(r['bits'])/n for r in runs]
            scores[m] = mean(values)
            print(book,m,round(scores[m],5),[round(x,5) for x in values])
            total[m] += n*scores[m]
        assert math.isclose(scores['spectral'],float(base['bpb']),rel_tol=1e-12)
        for i,m in enumerate(METHODS[1:]):
            wins[i] += scores['spectral']<scores[m]
        for m in ('tri','five'):
            total[m] += float(ref[book,m]['bpb'])*n
    print('weighted',count,{m:round(v/count,6) for m,v in total.items()})
    print('spectral wins vs transformer and jepa',wins)
    for m in METHODS:
        group = [r for (b,t,s),r in rows.items() if t==m]
        steps = [int(r['steps']) for r in group]
        print(m,'steps',min(steps),max(steps),'median CPU fit/eval',
              *(round(median(float(r[c]) for r in group),4) for c in ('cpu','eval_cpu')),
              'parameters',set(r['parameters'] for r in group))


if __name__ == '__main__':
    report(*map(Path,sys.argv[1:]))
