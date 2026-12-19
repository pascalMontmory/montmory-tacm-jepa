import csv
import math
from pathlib import Path
from statistics import mean
import sys


def report(rows, name):
    print(name, len(rows), 'pairs')
    for lang in ('en','fr'):
        print(lang, 'tokens/char, baseline bpc, gain bpc, relative bits %, perplexity %',
              *(round(mean(r[lang][k] for r in rows),5) for k in range(5)))
    print('larger gain in French (bpc, %, ppl)', *[
        sum(r['fr'][k]>r['en'][k] for r in rows) for k in (2,3,4)])


def check(folder):
    with open(folder/'paired.csv') as f:
        rows = list(csv.DictReader(f))
    with open(folder/'language.csv') as f:
        flags = list(csv.DictReader(f))
    assert len(rows)==24 and len(flags)==108
    full, clean, relabeled = [], [], []
    for i in range(4000,124000,10000):
        data = [r for r in rows if int(r['start'])==i]
        assert [r['lang'] for r in data]==['en','fr'] and data[0]['lines']==data[1]['lines']
        measures = {}
        for r in data:
            tokens, chars = int(r['tokens']), int(r['chars'])
            assert 0<tokens<2048 and chars>0
            raw, mixed = float(r['raw_nats']),float(r['mixed_nats'])
            assert raw>0 and 0<mixed<=raw+math.log(6)+1e-8
            gain = raw-mixed
            measures[r['lang']] = [tokens/chars,raw/chars/math.log(2),gain/chars/math.log(2),
                                   100*gain/raw,-100*math.expm1(-gain/tokens)]
        full.append(measures)
        votes = [r for r in flags if int(r['start'])==i]
        assert [int(r['offset']) for r in votes]==list(range(-1024,1,128))
        if all(int(r['en'])>0>int(r['fr']) for r in votes):
            clean.append(measures)
            relabeled.append(measures)
        elif all(int(r['en'])<0<int(r['fr']) for r in votes):
            print(i, 'reversed')
            relabeled.append({'en':measures['fr'],'fr':measures['en']})
        else:
            print(i, 'mixed')
    report(full,'as labeled')
    report(clean,'consistent')
    report(relabeled,'consistent + reversed corrected')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
