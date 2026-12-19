import csv
import math
import sys
from pathlib import Path
import numpy as np
from check import analyze
from run import BOOKS, N


def verify(folder):
    with open(folder/'controls.csv') as f:
        control = list(csv.DictReader(f))
    with open(folder/'scores.csv') as f:
        scores = list(csv.DictReader(f))
    assert len(control)==len(scores)==4*N
    for a,b in zip(control,scores):
        assert (a['book'],a['i']) == (b['book'],b['i'])
    for book in BOOKS:
        def col(data,k):
            return np.array([float(r[k]) for r in data if r['book']==book])
        p = col(scores,'p2048')
        for mode, span in [('rolling',N), ('local',2048)]:
            q = col(control,mode)
            b = col(control,mode+'_weight')
            assert np.all((0<q)&(q<=1))
            for i in range(0,N,span):
                idx = slice(i,i+span)
                analyze(book,2048,mode,p[idx],q[idx],b[idx])
            pp = math.exp(-np.log((1-b)*p+b*q).mean())
            print(book, mode, round(pp,6), 'gain %', round(100*(1-pp*math.exp(np.log(p).mean())),4))


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
