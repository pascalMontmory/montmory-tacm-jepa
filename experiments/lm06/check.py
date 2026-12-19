import csv
import math
import sys
from pathlib import Path
from statistics import mean, stdev

import torch
from scipy.stats import t
from run import Decoder, MODES, costs, fit, groups, logits


def unit():
    torch.manual_seed(6)
    table = torch.randn(49, 7).log_softmax(1)
    n = torch.zeros_like(table)
    n[:4, 0] = torch.tensor([9, 10, 100, 1000])
    size, level = groups(n, table)
    assert size[:4].tolist() == [0, 1, 2, 3]
    empty = costs(table, torch.zeros_like(table))
    _, b, _ = fit('adaptive', table, size, level, empty)
    assert torch.all(b == 1)
    x = torch.randint(0, 7, (2, 65))
    y = x.clone()
    y[:, 32:] = (y[:, 32:]+1)%7
    model = Decoder(7).eval()
    with torch.no_grad():
        torch.testing.assert_close(logits(model, x, table)[:, :32], logits(model, y, table)[:, :32])
    print('thresholds, empty groups, causal masking OK')


def report(folder):
    with open(folder/'raw.csv') as f:
        rows = list(csv.DictReader(f))
    data = {(r['lang'], int(r['seed']), r['mode']): r for r in rows}
    assert len(data) == len(rows) == 80
    with open(folder/'weights.csv') as f:
        groups_by_key = {}
        for r in csv.DictReader(f):
            key = r['lang'], int(r['seed']), r['mode']
            groups_by_key.setdefault(key, []).append(r)
    assert len(groups_by_key) == 64
    keep = True
    for lang in ('en', 'fr'):
        seeds = range(601, 609)
        def values(mode, k='nll'):
            return [float(data[lang, s, mode][k]) for s in seeds]
        cal = {}
        for mode in (*MODES, 'post'):
            for s in seeds:
                r = data[lang, s, mode]
                ns = [int(r[f'n{i}']) for i in range(3)]
                assert ns == [int(data[lang,s,'backoff'][f'n{i}']) for i in range(3)]
                assert sum(ns)%63 == 0
                total = float(r['first']) + sum(float(r[f's{i}']) for i in range(3))
                assert math.isclose(total/(sum(ns)//63*64), float(r['nll']), rel_tol=1e-12)
                if mode == 'post':
                    assert r['first'] == data[lang,s,'backoff']['first']
                    continue
                groups = groups_by_key[lang, s, mode]
                assert sorted(int(g['group']) for g in groups) == list(range(12))
                cal[s, mode] = sum(float(g['loss']) for g in groups)/sum(int(g['n']) for g in groups)
            print(lang, mode, 'test', round(mean(values(mode)), 7),
                  'levels', [round(mean(a/b for a,b in zip(values(mode,f's{i}'),
                                                          values(mode,f'n{i}'))), 6) for i in range(3)])
            if mode != 'post':
                print('cal', round(mean(cal[s, mode] for s in seeds), 7),
                      'setup/train', round(mean(values(mode,'setup')), 4), round(mean(values(mode,'seconds')), 4))
        for s in seeds:
            assert all(cal[s,b] <= cal[s,a]+1e-12 for a,b in zip(MODES, MODES[1:]))
        for mode in ('backoff','global','count','post'):
            d = [a-b for a,b in zip(values('adaptive'), values(mode))]
            upper = mean(d) + t.ppf(1-.05/4, 7)*stdev(d)/math.sqrt(8)
            print('adaptive -', mode, round(mean(d),7), 'wins', sum(x<0 for x in d),
                  'upper', round(upper,7) if mode in ('global','backoff') else 'exploratory')
            if mode in ('global','backoff'):
                keep &= upper < 0
    print('retain', bool(keep))


if __name__ == '__main__':
    unit()
    report(Path(sys.argv[1]))
