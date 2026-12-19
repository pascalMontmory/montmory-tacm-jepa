import csv
import math
import sys
from fractions import Fraction
from itertools import product
from statistics import mean, stdev

import torch
from scipy.stats import t
from run import EQUAL, MODES, QUOTAS, allocate, draws, stratified


def check_design():
    feasible = {x for x in product(range(1, 10), repeat=4) if sum(x) == 12}
    assert len(QUOTAS) == len(feasible) == 165 and set(QUOTAS) == feasible
    assert allocate([1, 1, 1, 1.99]) == EQUAL
    assert allocate([1, 1, 1, 2.01]) != EQUAL
    order = torch.arange(80).view(4, 20)
    offsets = draws(2, 20, 1, (4, 9))
    for ns in QUOTAS:
        ids, weights = stratified(order, offsets, ns)
        for i, n in enumerate(ns):
            mask = ids//20 == i
            assert (mask.sum(1) == n).all()
            torch.testing.assert_close((weights*mask).sum(1), torch.full((2,), .25))


def certificate(row):
    ns = tuple(int(row[f'n{i}']) for i in range(1, 5))
    v = [Fraction(row[f'v{i}']) for i in range(1, 5)]
    assert min(v) > 0 and ns in QUOTAS
    # Rational arithmetic on the recorded decimals. Support each of
    # the 4*9 scalar inequalities in integer_certificate.
    p = max(x/(n*(n+1)) for n, x in zip(ns, v) if n < 9)
    for n, x in zip(ns, v):
        assert all(x/n+p*n <= x/k+p*k for k in range(1, 10))
    if max(v) <= 2*min(v):
        assert sum(x/n for x, n in zip(v, ns)) == sum(v)/3
    # Continuous optimum divided by equal-allocation objective.
    gap = 1 - sum(math.sqrt(x) for x in v)**2 / (4*float(sum(v)))
    return ns, float(max(v)/min(v)), gap


def report(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    data = {(r['lang'], int(r['seed']), r['mode']): r for r in rows}
    assert len(data) == len(rows) == 64
    for r in rows:
        assert int(r['targets']) == (614400 if r['mode']=='iid16' else 460800)
        assert math.isfinite(float(r['nll']))
        assert float(r['seconds']) >= float(r['sort']) + float(r['pilot'])
    keep = True
    for lang in ('en', 'fr'):
        seeds = range(401, 409)
        def values(mode, key='nll'):
            return [float(data[lang, s, mode][key]) for s in seeds]
        verified = [certificate(data[lang, s, 'quota']) for s in seeds]
        print(lang, 'equal', sum(n == EQUAL for n, _, _ in verified),
              'ratios', min(r for _, r, _ in verified), max(r for _, r, _ in verified))
        print('continuous reduction mean and max', mean(x[2] for x in verified),
              max(x[2] for x in verified))
        for mode in MODES:
            print(mode, *(round(mean(values(mode, k)), 6)
                          for k in ('nll', 'seconds', 'sort', 'pilot')))
        for mode in ('iid16', 'iid12', 'equal'):
            delta = [x-y for x, y in zip(values('quota'), values(mode))]
            upper = mean(delta) + t.ppf(1-.05/6, 7)*stdev(delta)/math.sqrt(8)
            keep &= upper < (.010 if mode == 'iid16' else 0.)
            print('quota -', mode, 'mean', round(mean(delta), 6), 'upper', round(upper, 6))
    print('retain', bool(keep))


if __name__ == '__main__':
    check_design()
    report(sys.argv[1])
