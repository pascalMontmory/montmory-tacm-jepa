"""Minimum cost of four disjoint edges on each of the 192 batches."""
import csv
from itertools import combinations
from pathlib import Path
import numpy as np
from optimum import EDGES


def minimum(cost):
    # For each even subset, pair its smallest vertex in every possible way.
    prev = {(): np.zeros_like(cost[0, 1])}
    for size in (2, 4, 6, 8):
        current = {}
        for subset in combinations(range(16), size):
            first, rest = subset[0], subset[1:]
            current[subset] = np.minimum.reduce([
                cost[first, j] + prev[rest[:k]+rest[k+1:]] for k, j in enumerate(rest)])
        prev = current
    return np.minimum.reduce(list(prev.values()))/256


def verify(folder):
    with open(folder/'distances.csv') as f:
        rows = list(csv.DictReader(f))
    with open(folder/'gradient.csv') as f:
        audit = list(csv.DictReader(f))
    assert len(rows) == len(audit) == 192
    for a, b in zip(rows, audit):
        assert all(a[k] == b[k] for k in ('lang', 'seed', 'batch'))
    cost = {(i,j): np.array([float(r[f'd{i}_{j}']) for r in rows]) for i,j in EDGES}
    assert all(np.isfinite(v).all() and (v >= 0).all() for v in cost.values())
    subset = np.array([float(r['subset']) for r in audit])
    np.testing.assert_allclose(sum(cost.values())/(16*720), subset, rtol=1e-10)
    np.testing.assert_allclose(sum(cost[i,i+1] for i in range(0,8,2))/256,
                               [float(r['random']) for r in audit], rtol=1e-10)
    best = minimum(cost)
    for k in ('match', 'random', 'oracle'):
        assert np.all(best <= np.array([float(r[k]) for r in audit])+1e-12)
    for lang in ('en', 'fr'):
        ix = np.array([r['lang']==lang for r in rows])
        print(lang, 'minimum ratio', best[ix].mean()/subset[ix].mean(),
              'wins', (best[ix]<subset[ix]).sum())


if __name__ == '__main__':
    import sys
    verify(Path(sys.argv[1]))
