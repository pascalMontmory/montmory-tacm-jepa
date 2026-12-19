import csv
import math
import sys
from pathlib import Path
from statistics import mean,median
from itertools import product

BOOKS = ['1342','1661','13951','13846']
MODES = ['dense','fixed','adaptive']


def series(folder,first,verbose=True):
    seeds = range(first,first+8)
    data = {}
    for seed in seeds:
        with open(folder/f'{seed}.csv') as f:
            rows = list(csv.DictReader(f))
        assert len(rows)==6
        for r in rows:
            budget = int(r['budget'])
            assert int(r['seed'])==seed and 0<float(r['before'])<budget<=float(r['cpu'])
            assert all(0<float(r[b])<math.inf for b in BOOKS+['wall','cpu'])
            assert 0<int(r['steps'])<8192
            r['loss'] = mean(float(r[b]) for b in BOOKS)
            data[seed,r['mode'],budget]=r
    assert set(data)==set(product(seeds,MODES,[2,4]))
    for s,m in product(seeds,MODES):
        assert int(data[s,m,2]['steps'])<int(data[s,m,4]['steps'])
    summary = {}
    for budget in (2,4):
        def losses(mode):
            return [data[s,mode,budget]['loss'] for s in seeds]
        over = max(float(data[s,m,budget]['cpu'])/budget-1 for s,m in product(seeds,MODES))
        if verbose:
            print(first,budget,'baseline',mean(losses('dense')),'worst overrun %',100*over)
        for mode in MODES:
            diff = [a-b for a,b in zip(losses('dense'),losses(mode))]
            wins = sum(d>0 for d in diff)
            steps = mean(int(data[s,mode,budget]['steps']) for s in seeds)
            wall = median(float(data[s,mode,budget]['wall']) for s in seeds)
            beats = mean(losses('fixed'))>mean(losses(mode))
            passed = mean(diff)>=.01 and wins>=7 and over<=.01 and (mode!='adaptive' or beats)
            summary[budget,mode] = diff
            if verbose:
                print(mode,steps,round(wall,4),round(mean(diff),6),wins,'passes' if budget==4 and passed else '-')
    return summary


if __name__=='__main__':
    for first in (801,901):
        series(Path(sys.argv[1]),first)
