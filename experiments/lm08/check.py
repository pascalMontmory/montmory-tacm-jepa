import csv
import math
import sys
from pathlib import Path

import numpy as np
from scipy.special import logsumexp
from run import BOOKS, GRID, N, Memory

HEADER = ['book','context','memory','raw_ppl','ppl','gain_pct','after256_pct',
          'mean_weight','last_weight','best_constant','regret','max_prefix_regret']


def tests():
    seq = [1,2,1,2,3,1,2,1,0,1,3]
    m = Memory(seq[:2], 4)
    for i in range(2,len(seq)):
        before = m.entries()
        h = tuple(seq[i-2:i])
        q = [m.prob(h, j) for j in range(4)]
        assert math.isclose(sum(q), 1.) and min(q)>0 and m.entries()==before
        for j in range(4):
            p = (seq[:i].count(j)+.25)/(i+1)
            for k in (1,2):
                after = [seq[t] for t in range(k,i) if seq[t-k:t]==seq[i-k:i]]
                p = (after.count(j)+10*p)/(len(after)+10)
            assert math.isclose(p,q[j])
        m.observe(h,seq[i])


def analyze(book, span, name, p, q, recorded):
    # Reconstruct each posterior directly from cumulative expert losses.
    b = np.array(GRID)
    scores = (1-b)*p[:,None] + b*q[:,None]
    ll = np.log(scores).cumsum(axis=0)
    history = np.vstack([np.zeros(len(b)), ll[:-1]])
    posterior = np.exp(history-logsumexp(history, axis=1, keepdims=True))
    weights = posterior@b
    np.testing.assert_allclose(weights, recorded, atol=1e-10, rtol=1e-10)
    mixed = np.log((1-weights)*p+weights*q)
    cumulative = mixed.cumsum()
    np.testing.assert_allclose(cumulative, logsumexp(ll,axis=1)-math.log(len(b)),
                               atol=1e-8, rtol=0)
    regret = ll.max(axis=1)-cumulative
    assert regret.max() <= math.log(6)+1e-8 and regret.min() >= -1e-8
    raw = np.log(p)
    after = np.arange(len(p))%2048 >= 256
    def gain(x):
        return 100*(1-np.exp(x.mean()))
    return [book,span,name,math.exp(-raw.mean()),math.exp(-mixed.mean()),
            gain(raw-mixed),gain((raw-mixed)[after]),weights.mean(),weights[-1],
            b[ll[-1].argmax()],regret[-1],regret.max()]


def report(folder):
    with open(folder/'scores.csv') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==len(BOOKS)*N
    summary = []
    for book in BOOKS:
        subset = [r for r in rows if r['book']==book]
        assert [int(r['i']) for r in subset]==list(range(N))
        def col(key):
            return np.array([float(r[key]) for r in subset])
        assert col('fixed')[0] == col('online')[0]
        shared = np.arange(N)%2048 < 256
        np.testing.assert_allclose(col('p256')[shared],col('p2048')[shared],rtol=1e-3,atol=1e-9)
        for span in (256,2048):
            p = col('p'+str(span))
            for name in ('fixed','online'):
                q = col(name)
                assert np.all((0<p)&(p<=1)&(0<q)&(q<=1))
                summary.append(analyze(book,span,name,p,q,col(name[0]+str(span))))
    return summary


if __name__ == '__main__':
    tests()
    folder = Path(sys.argv[1])
    rows = report(folder)
    if sys.argv[2:] == ['--write']:
        with open(folder/'summary.csv','x') as out:
            csv.writer(out,lineterminator='\n').writerows([HEADER]+rows)
    with open(folder/'summary.csv') as f:
        saved = list(csv.reader(f))
    assert saved[0]==HEADER and len(saved)==len(rows)+1
    for row,rec in zip(rows,saved[1:]):
        assert rec[:3]==list(map(str,row[:3]))
        np.testing.assert_allclose(list(map(float,rec[3:])),row[3:],atol=1e-8,rtol=1e-8)
        print(*row[:3],*(round(v,5) for v in row[3:]))
    fixed = {r[0]:r[4] for r in rows if r[1:3]==[2048,'fixed']}
    online = [r for r in rows if r[1:3]==[2048,'online']]
    print('retain', all(r[4]<r[3] for r in online) and sum(r[4]<fixed[r[0]] for r in online)>=3)
