import csv
import math
import sys
from pathlib import Path
from statistics import mean, stdev

import torch
from scipy.stats import t
from run import B, MODES, T, rank_windows, sample


def tests():
    train = torch.randint(0, 7, (T+3*B+5,), generator=torch.Generator().manual_seed(7))
    order = rank_windows(train)
    size = 3*B
    assert sorted(order.tolist()) == list(range(size))
    surprise = -(torch.bincount(train).double()/len(train)).log()
    scores = surprise[train[1:]].unfold(0, T, 1)[:size].mean(1)
    torch.testing.assert_close(scores[order], scores.sort().values)
    for mode in MODES:
        ids = sample(mode, size, 100, 8, order)
        assert ids.min() >= 0 and ids.max() < size
        if mode == 'rarity':
            ids = order.argsort()[ids]
        if mode != 'iid':
            assert torch.all(ids//3 == torch.arange(B))
        else:
            assert (ids//3 != torch.arange(B)).any()
    # Exact finite population variances of a synthetic vector gradient.
    g = torch.stack([scores, scores.sin(), scores.square()], 1)[order].view(B, 3, 3)
    total = g.flatten(0, 1).var(0, unbiased=False)
    within = g.var(1, unbiased=False).mean(0)
    between = g.mean(1).var(0, unbiased=False)
    torch.testing.assert_close(total/B, (within+between)/B)
    print('ranking, strata and finite variance decomposition OK')


def read(path, col):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    keyed = {(r['lang'], int(r['seed']), r[col]): r for r in rows}
    assert len(keyed) == len(rows) == 16*(3 if col == 'mode' else 2)
    return keyed


def report(folder):
    data = read(folder/'raw.csv', 'mode')
    noise = read(folder/'noise.csv', 'step')
    seeds = range(301, 309)
    keep = True
    for lang in ('en', 'fr'):
        def scores(mode, field='nll'):
            return [float(data[lang, s, mode][field]) for s in seeds]
        for mode in MODES:
            print(lang, mode, *[round(mean(scores(mode, k)), 7)
                                for k in ('nll', 'setup', 'seconds')])
        diff = [x-y for x, y in zip(scores('rarity'), scores('iid'))]
        center = mean(diff)
        width = t.ppf(.9875, 7)*stdev(diff)/math.sqrt(8)
        keep &= center+width < 0 and mean(scores('rarity')) < mean(scores('position'))
        print('delta', center, center-width, center+width, 'wins', sum(d<0 for d in diff))
        for step in ('200', '600'):
            for mode in ('position', 'rarity'):
                ratios = []
                for seed in seeds:
                    row = noise[lang, seed, step]
                    ratio = float(row[mode])/float(row['iid'])
                    assert 0 < ratio < math.inf
                    ratios.append(ratio)
                print(step, mode, mean(ratios), sum(x < 1 for x in ratios))
    print('retain', bool(keep))


if __name__ == '__main__':
    tests()
    report(Path(sys.argv[1]))
