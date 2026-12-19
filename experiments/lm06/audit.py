"""Recompute the LM-06 grid with NumPy counts and SciPy logsumexp."""
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.special import logsumexp
import torch

from run import corpus


def audit(rows, lang, path, seed):
    v, train, cal, _ = corpus(lang, path)
    gen = torch.Generator().manual_seed(seed+1000)
    offsets = torch.randint(len(train)-64, (400, 16), generator=gen).numpy()
    sequences = train.numpy()[offsets[..., None]+np.arange(65)]
    n = np.zeros((v, v, v), dtype=np.int64)
    np.add.at(n, (sequences[..., :-2], sequences[..., 1:-1], sequences[..., 2:]), 1)
    lower = n.sum(axis=0)+1
    lower = lower.astype('float32')/lower.sum(axis=1, keepdims=True).astype('float32')
    total = n.sum(axis=2)
    q = (n.astype('float32')+10*lower)/(total[..., None]+10).astype('float32')
    logq = torch.from_numpy(q).log().double().numpy()
    count = np.digitize(total, [10, 100, 1000])
    entropy = np.digitize(-(np.exp(logq)*logq).sum(axis=2), [1.5, 2.5])
    group = 3*count+entropy
    a, b, y = cal.numpy()[:-2], cal.numpy()[1:-1], cal.numpy()[2:]
    codes = group[a, b]
    grid = sorted(range(10, 31), key=lambda k: (abs(k-20), k))
    costs = []
    for k in grid:
        scores = logq*(k/20)
        ce = logsumexp(scores, axis=2)[a,b]-scores[a,b,y]
        costs.append(np.bincount(codes, weights=ce, minlength=12))
    costs = np.stack(costs)
    for mode in ('backoff', 'global', 'count', 'adaptive'):
        recorded = rows[lang, seed, mode]
        assert sorted(recorded) == list(np.unique(group))
        for code, row in recorded.items():
            pooled = {'global': costs.sum(1), 'count': costs[:, 3*(code//3):3*(code//3)+3].sum(1),
                      'adaptive': costs[:, code], 'backoff': np.zeros(len(grid))}[mode]
            idx = pooled.argmin()
            assert float(row['weight']) == grid[idx]/20
            assert int(row['n']) == (codes == code).sum()
            np.testing.assert_allclose(float(row['loss']), costs[idx, code], rtol=1e-10)


if __name__ == '__main__':
    torch.set_num_threads(1)
    rows = {}
    with open(Path(sys.argv[1])/'weights.csv') as f:
        for r in csv.DictReader(f):
            rows.setdefault((r['lang'], int(r['seed']), r['mode']), {})[int(r['group'])] = r
    for lang, path in zip(('en', 'fr'), sys.argv[2:], strict=True):
        for s in range(601, 609):
            audit(rows, lang, path, s)
        print(lang, 'all group counts, grid minima and calibration losses OK')
