"""Recompute paired decisions and audit lagged weights without retraining."""
import csv
import math
import sys
from itertools import product
from pathlib import Path
from statistics import mean,median

BOOKS = ['1342','1661','13951','13846']
MODES = ['dense','fixed','fade','adaptive','both']
STEPS = range(64,1025,64)


def series(folder,first,verbose=True):
    data = {}
    seeds = range(first,first+8)
    for seed in seeds:
        with open(folder/f'{seed}.csv') as f:
            rows = list(csv.DictReader(f))
        assert len(rows)==80
        for r in rows:
            mode,t = r['mode'],int(r['step'])
            assert int(r['seed'])==seed
            assert all(0<float(r[b])<math.inf for b in BOOKS+['seconds'])
            r['loss'] = mean(float(r[b]) for b in BOOKS)
            data[seed,mode,t] = r
    assert set(data)==set(product(seeds,MODES,STEPS))
    for seed,mode in product(seeds,MODES):
        c = v = last = 0.
        for t in STEPS:
            row = data[seed,mode,t]
            assert float(row['seconds'])>last
            last = float(row['seconds'])
            avg = float(row['alpha'])
            assert 0<=avg<=1 and 0<=int(row['zeros'])+int(row['ones'])<=64
            i = t-63
            b = 0. if mode=='dense' else 1.
            if mode in ('adaptive','both') and i>64:
                b = min(1.,max(0.,c/v)) if v>0 else 0.
            if mode in ('fade','both'):
                b *= min(1.,max(0.,(768-i)/512))
            assert abs(float(row['first'])-b)<1e-12
            if mode=='fade':
                assert avg==mean(min(1.,max(0.,(768-j)/512)) for j in range(i,t+1))
            if mode in ('dense','fixed'):
                assert avg==b
            if mode in ('fade','both') and t>768:
                assert avg==0
            c,v = float(row['C']),float(row['V'])
            assert math.isfinite(c) and 0<=v<math.inf
            if (t==64 and mode!='dense') or (mode=='fade' and t<=256):
                assert row['loss']==data[seed,'fixed',t]['loss']
    def loss(s,m,t):
        return data[s,m,t]['loss']
    summary = {}
    if verbose:
        print(first,'baseline',mean(loss(s,'dense',1024) for s in seeds))
    for m in MODES[1:]:
        curve = [[loss(s,'dense',t)-loss(s,m,t) for s in seeds] for t in STEPS]
        gains = curve[-1]
        wins = sum(d>0 for d in gains)
        fixed = mean(loss(s,'fixed',1024)-loss(s,m,1024) for s in seeds)
        ratio = median(float(data[s,m,1024]['seconds'])/float(data[s,'dense',1024]['seconds'])
                       for s in seeds)
        weights = [mean(float(data[s,m,t]['alpha']) for s in seeds) for t in STEPS]
        summary[m] = ([mean(d) for d in curve],weights)
        if verbose:
            print(m,'256/512/768/1024',*[round(mean(d),6) for d in curve[3::4]],
                  'wins',wins,'vs fixed',round(fixed,6),'time',round(ratio,4),
                  'retain',mean(gains)>=.01 and wins>=7 and fixed>0 and ratio<=1.1)
            if m=='adaptive':
                print('post hoc wins vs fixed',sum(loss(s,m,1024)<loss(s,'fixed',1024) for s in seeds))
            if m in ('adaptive','both'):
                print('weights',*[round(w,3) for w in weights[3::4]])
    return summary


def transfer(folder):
    with open(Path(__file__).resolve().parents[1]/'lm21/results/large.csv') as f:
        pilot = list(csv.DictReader(f))
    with open(folder/'transfer.csv') as f:
        test = list(csv.DictReader(f))
    assert len(pilot)==len(test)==32
    for start in [8192,16384]:
        old = [r for r in pilot if int(r['start'])==start]
        new = [r for r in test if int(r['start'])==start+4096]
        for rows in [old,new]:
            assert {(r['book'],int(r['window'])) for r in rows}==set(product(BOOKS,range(4)))
            for r in rows:
                assert 0<=float(r['gap'])<1e-7
                assert math.isclose(float(r['new']),float(r['raw'])+float(r['energy'])+
                                    2*float(r['cross']),rel_tol=1e-6)
        coef = min(1.,max(0.,-sum(float(r['cross']) for r in old)/sum(float(r['energy']) for r in old)))
        def avg(k):
            return mean(float(r[k]) for r in new)
        raw = avg('raw')-avg('mean_sq')
        fixed = avg('new')-avg('new_mean_sq')
        corrected = raw+2*coef*avg('cross')+coef**2*avg('energy')
        assert min(raw,fixed,corrected)>0
        print(start+4096,'b',coef,'raw',raw,'fixed gain',1-fixed/raw,'transfer gain',1-corrected/raw)


if __name__=='__main__':
    folder = Path(sys.argv[1])
    for first in (601,701):
        series(folder,first)
    if "--training-only" not in sys.argv:
        transfer(folder)
