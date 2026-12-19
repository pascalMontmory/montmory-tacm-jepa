import csv
from statistics import mean, stdev
from scipy.stats import t
import torch
from run import Decoder, counts, frequencies, calibrate, prior, logits


def unit():
    torch.manual_seed(0)
    x = torch.randint(0, 5, (3, 65))
    n = counts(x, 5)
    exact = torch.zeros_like(n)
    for row in x.tolist():
        for i, j, k in zip(row, row[1:], row[2:]):
            exact[5*i+j, k] += 1
    assert torch.equal(n, exact)
    q = frequencies(n)
    cal = torch.randint(0, 5, (100,))
    z = torch.stack([q[i*5+j] for i, j in zip(cal, cal[1:-1])]).double()-.2
    f = torch.nn.functional.one_hot(cal[2:], 5).double()-.2
    w = calibrate(q, cal)
    for b in (0., .9, 1.):
        torch.testing.assert_close((f-b*z).square().sum(),
            (f-w*z).square().sum()+z.square().sum()*(b-w)**2)
    model = Decoder(5).eval()
    for mode in ('fixed', 'backoff'):
        tab = prior(mode, n, q, .9)
        torch.testing.assert_close(tab.exp().sum(1), torch.ones(25))
        altered = x.clone()
        altered[:, 32:] = 0
        with torch.no_grad():
            torch.testing.assert_close(logits(model, x, tab)[:, :32],
                                       logits(model, altered, tab)[:, :32])
    print('counts, Brier identity, normalization, causality OK')


def report(raw, post):
    with open(raw) as f:
        rows = list(csv.DictReader(f))
    with open(post) as f:
        mix = list(csv.DictReader(f))
    assert len(rows) == 64 and len(mix) == 16
    for lang in ('en', 'fr'):
        print(lang)
        d = {(int(r['seed']), r['mode']): r for r in rows if r['lang'] == lang}
        p = {int(r['seed']): r for r in mix if r['lang'] == lang}
        seeds = range(201, 209)
        def values(mode, key='nll'):
            return [float(d[s, mode][key]) for s in seeds]
        def post_values(key):
            return [float(p[s][key]) for s in seeds]
        for mode in ('plain', 'fixed', 'fit', 'backoff'):
            print(mode, *(round(mean(values(mode, k)), 6)
                  for k in ('nll', 'accuracy', 'setup', 'seconds')),
                  'table', mean(values(mode, 'table_nll')) if mode != 'plain' else '-')
        for name, mode, key in [('plain','plain','nll'), ('table','backoff','table_nll')]:
            assert max(abs(a-b) for a,b in zip(post_values(name), values(mode,key))) < 2e-6
        delta = [a-b for a,b in zip(values('fit'), values('fixed'))]
        m = mean(delta)
        h = t.ppf(.9875, 7)*stdev(delta)/8**.5
        print('weight', mean(values('fit','raw_weight')), 'delta', m, m-h, m+h)
        print('post', {k:round(mean(post_values(k)), 6) for k in
                       ('weight', 'grid_weight', 'half', 'fit', 'grid')})
        print('wins vs table, grid, plain', [sum(a<b for a,b in
              zip(values('backoff'), post_values(k))) for k in ('table','grid','plain')])


if __name__ == '__main__':
    import sys
    torch.set_num_threads(1)
    unit()
    report(*sys.argv[1:])
