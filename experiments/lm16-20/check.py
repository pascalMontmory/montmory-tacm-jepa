import csv
import math
import sys
from pathlib import Path
from statistics import mean,median

MODES = ['iid','lm16','lm17','equal','lm18','lm19','lm20']
BOOKS = ['1342','1661','13951','13846']


def check(folder,first):
    seeds = range(first,first+8)
    data = {}
    for seed in seeds:
        with open(Path(folder)/f'{seed}.csv') as f:
            rows = list(csv.DictReader(f))
        assert len(rows)==28
        for mode in MODES:
            part = [r for r in rows if r['mode']==mode]
            assert [int(r['step']) for r in part]==[64,128,192,256]
            last = 0
            for r in part:
                assert int(r['seed'])==seed and last<float(r['seconds'])<math.inf
                last = float(r['seconds'])
                assert all(0<float(r[b])<math.inf for b in BOOKS)
                if mode in ('lm16','lm20'):
                    assert all(0<float(r[k])<math.inf for k in ('raw','corrected'))
                if mode in ('equal','lm17'):
                    n = list(map(int,r['allocation']))
                    assert len(n)==4 and min(n)>0 and sum(n)==8
                    if mode=='equal':
                        assert n==[2]*4
                data[seed,mode,int(r['step'])] = r
    for seed in seeds:
        for step in (64,128,192,256):
            row = data[seed,'lm17',step]
            if row['allocation']=='2222':
                assert all(row[b]==data[seed,'equal',step][b] for b in BOOKS)
    def loss(seed,mode,t):
        return mean(float(data[seed,mode,t][b]) for b in BOOKS)
    print(folder,'baseline',mean(loss(s,'iid',256) for s in seeds))
    print('allocation',[data[s,'lm17',256]['allocation'] for s in seeds])
    stats = {}
    for mode,ref in [(m,'iid') for m in MODES[1:]]+[('lm17','equal')]:
        gains = [loss(s,ref,256)-loss(s,mode,256) for s in seeds]
        cost = median(float(data[s,mode,256]['seconds'])/float(data[s,ref,256]['seconds']) for s in seeds)
        wins = sum(d>0 for d in gains)
        print(mode,ref,'gain',round(mean(gains),6),'wins',wins,'cost',round(cost,4),
              'retain',mean(gains)>=.01 and wins>=7 and cost<=1.1)
        if ref=='iid':
            stats[mode] = gains
        if mode in ('lm16','lm20'):
            print('variance ratios',*[round(mean(float(data[s,mode,t]['corrected'])/
                  float(data[s,mode,t]['raw']) for s in seeds),4) for t in (64,128,192,256)])
    return stats


if __name__=='__main__':
    check(sys.argv[1],int(sys.argv[2]))
