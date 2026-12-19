import csv
import itertools
import math
import sys
from pathlib import Path
from statistics import mean, stdev

import torch
from scipy.stats import t
from run import MODES, greedy, hist, pair_error, select


def tests():
    gen = torch.Generator().manual_seed(7)
    batch = torch.randint(0, 20, (3, 16, 65), generator=gen)
    features = hist(batch, 20)
    pairs, rest = greedy(features)
    for x, p, r in zip(features, pairs, rest):
        free = set(range(16))
        for i, j in p.tolist():
            assert i != j and i in free and j in free
            assert (x[i]-x[j]).square().sum() == min(
                (x[u]-x[v]).square().sum() for u, v in itertools.combinations(free, 2))
            free.difference_update((i, j))
        assert sorted(free) == r.tolist()
    duplicate = torch.cat([batch[:, :12], batch[:, :4]], 1)
    reduced, w = select('match', duplicate, 20, 7)
    assert torch.equal((reduced*w[None, :, None]).sum(1), duplicate.float().mean(1))
    # Enumerate every sign pattern and every subset for a fixed gradient bank.
    g = torch.randn(16, 11, dtype=torch.float64, generator=gen)
    coins = torch.tensor(list(itertools.product(range(2), repeat=4)))
    representatives = pairs[0][torch.arange(4), coins]
    estimator = (2*g[representatives].sum(1)+g[rest[0]].sum(0))/16
    torch.testing.assert_close(estimator.mean(0), g.mean(0))
    def mse(estimate):
        return (estimate-g.mean(0)).square().sum(1).mean().item()
    assert math.isclose(mse(estimator), pair_error(g, pairs[0]))
    subsets = torch.tensor(list(itertools.combinations(range(16), 12)))
    assert math.isclose(mse(g[subsets].mean(1)), (g-g.mean(0)).square().sum().item()/720)
    print('Greedy matching, duplicates, 16 coin patterns and 1820 subsets OK')


def report(folder):
    with open(folder/'raw.csv') as f:
        rows = list(csv.DictReader(f))
    data = {(r['lang'], int(r['seed']), r['mode']): r for r in rows}
    assert len(rows) == len(data) == 64
    for r in rows:
        assert int(r['targets']) == (614400 if r['mode']=='full' else 460800)
        assert 0 < float(r['nll']) < math.inf
        assert 0 <= float(r['selection']) <= float(r['seconds'])
    with open(folder/'gradient.csv') as f:
        audit = list(csv.DictReader(f))
    bank = {(r['lang'], int(r['seed']), int(r['batch'])): r for r in audit}
    assert len(bank) == len(audit) == 192
    keep = True
    for lang in ('en', 'fr'):
        seeds = range(501, 509)
        def values(mode, key='nll'):
            return [float(data[lang, s, mode][key]) for s in seeds]
        for mode in MODES:
            print(lang, mode, *(round(mean(values(mode, k)), 7)
                                for k in ('nll', 'selection', 'seconds')))
        for mode in ('full', 'short'):
            diff = [a-b for a, b in zip(values('match'), values(mode))]
            upper = mean(diff)+t.ppf(1-.05/4, 7)*stdev(diff)/math.sqrt(8)
            print('match -', mode, mean(diff), 'upper', upper)
            keep &= upper < (.010 if mode == 'full' else 0.)
        def errors(k):
            return [float(bank[lang, s, i][k]) for s in seeds for i in range(12)]
        for k in ('subset', 'random', 'match', 'oracle', 'duplicate'):
            e = errors(k)
            assert all(0 <= v < math.inf for v in e)
            print(lang, k, 'mse', mean(e), 'ratio', mean(e)/mean(errors('subset')),
                  'wins', sum(a<b for a,b in zip(e, errors('subset'))))
    print('retain', bool(keep))


if __name__ == '__main__':
    torch.set_num_threads(1)
    tests()
    report(Path(sys.argv[1]))
