import csv
import math
import sys
from pathlib import Path
from statistics import median


def check(folder):
    with open(folder/'gradients.csv') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==544
    for mode in ('compact','drop'):
        part = [r for r in rows if r['mode']==mode]
        assert len(set(r['name'] for r in part))==len(part)==272
        assert sum(int(r['numel']) for r in part)==134515008
        assert len({(r['loss'],r['ref_loss']) for r in part})==1
        gap = abs(float(part[0]['loss'])-float(part[0]['ref_loss']))
        rel = math.sqrt(sum(float(r['error_norm'])**2 for r in part)/
                        sum(float(r['ref_norm'])**2 for r in part))
        assert math.isfinite(rel) and math.isfinite(gap)
        print(mode,'absolute loss gap',gap,'relative gradient error',rel)
        if mode=='compact':
            assert gap<=1e-5 and rel<=1e-4
        else:
            assert rel>1e-4
    with open(folder/'timing.csv') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==36
    for scope in ('block','full'):
        data = [r for r in rows if r['scope']==scope]
        times = {'select':[], 'compact':[]}
        for i in range(9):
            pair = [r for r in data if int(r['pair'])==i]
            assert [r['mode'] for r in pair]==list(times)[::1 if i%2 else -1]
            assert abs(float(pair[0]['loss'])-float(pair[1]['loss'])) <= 1e-5
            for r in pair:
                if i:
                    value = float(r['seconds'])
                    assert 0<value<math.inf
                    times[r['mode']].append(value)
        a,b = times.values()
        gain = 100*(1-median(b)/median(a))
        print(scope,median(a),median(b),gain,sum(x>y for x,y in zip(a,b)))
        if scope=='full':
            print('retain',gain>=5)


def check_mass(folder):
    with open(folder/'mass.csv') as f:
        rows = list(csv.DictReader(f))
    data = {}
    for r in rows:
        key = tuple(int(r[k]) for k in ('cut','head','position'))
        mass,err,bound,slack = (float(r[k]) for k in ('deleted_mass','max_error','max_bound','min_slack'))
        assert all(map(math.isfinite,(mass,err,bound,slack)))
        assert 0<=mass<=1+1e-10 and 0<=err<=bound+1e-10 and slack>=-1e-10
        data[key] = mass
    assert len(rows)==len(data)==3456
    for cut in (1,128,384):
        print('cut',cut,'median mass',median(data[cut,h,t] for h in range(9) for t in range(384,512)))
    for h in range(9):
        for t in range(384,512):
            assert data[1,h,t]<=data[128,h,t]<=data[384,h,t]
    return data


if __name__ == '__main__':
    check(Path(sys.argv[1]))
    check_mass(Path(sys.argv[1]))
