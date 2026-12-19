import csv
import math
import statistics
import sys
from collections import Counter

import torch
from scipy.stats import t
from run import Decoder, MODES, T, choose, loss


def check():
    for last in (None, 1, 2):
        for mode, repeats in [('iid', 20), ('sticky', 27), ('switch', 13)]:
            draws = [choose(mode, last, u)[0] for u in range(40)]
            if last:
                assert Counter(i for i, _ in draws)[last] == repeats
            for index in (1, 2):
                assert math.isclose(sum(w for i, w in draws if i == index), 20)
    torch.manual_seed(1)
    model = Decoder(65)
    a = torch.arange(T+1).unsqueeze(0)
    b = a.clone()
    b[:, 32:] = 0
    for training in (True, False):
        model.train(training)
        with torch.set_grad_enabled(training):
            h = model(a[:, :-1])
            torch.testing.assert_close(h[:, :32], model(b[:, :-1])[:, :32])
            for i, step in enumerate([1, 2, 4]):
                logp = model.head[i](h).log_softmax(-1)
                expected = torch.stack([-logp[0, j, j+step] for j in range(T+1-step)])
                torch.testing.assert_close(loss(model, h, a, i), expected.mean())
    print('causality, offsets, probabilities, weights OK')


def report(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    seeds = range(101, 109)
    data = {(int(r['seed']), r['mode']): float(r['nll']) for r in rows}
    assert len(rows) == len(data) == 40
    for mode in MODES:
        mean = statistics.mean(data[s, mode] for s in seeds)
        sec = statistics.mean(float(r['seconds']) for r in rows if r['mode'] == mode)
        print(mode, round(mean, 6), round(sec, 3))
    diff = [data[s, 'sticky'] - data[s, 'iid'] for s in seeds]
    d = statistics.mean(diff)
    w = t.ppf(.975, 7)*statistics.stdev(diff)/math.sqrt(8)
    print('sticky - iid', d, (d-w, d+w), 'wins', sum(x < 0 for x in diff))
    print('continue', bool(d+w < 0 and
          sum(data[s, 'sticky']-data[s, 'next'] for s in seeds) < 0))


if __name__ == '__main__':
    check()
    report(sys.argv[1])
