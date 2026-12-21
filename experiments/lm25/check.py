from collections import Counter
import csv
import io
import math
import sys
from pathlib import Path
from design import DIGITS, MODES, questions


def decode(table, mode, width=3):
    def score(branch, digit):
        raw, pos, neg, one, two, q = table[branch, digit]
        if mode in ('memory', 'hybrid', 'neutral_memory'):
            raw += .1*math.log(q)
        if mode in ('contrast', 'hybrid'):
            raw += .25*(pos-neg)
        if mode in ('neutral', 'neutral_memory'):
            raw += .25*(one-two)
        return raw
    keep = sorted(DIGITS, key=lambda x: -score(-1, x))[:width]
    return min(((x, y) for x in keep for y in DIGITS),
               key=lambda p: (-(score(-1, p[0])+score(*p)), p))


def calculate(a, op, b):
    assert op in ('+', '-')
    return int(a) + (1 if op == '+' else -1)*int(b)


def report(folder):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(['id', 'question', 'step', 'answer', *MODES])
    correct = {m: [] for m in MODES}
    both = dict.fromkeys(MODES, 0)
    cases = questions()
    total, space, equals = Counter(), Counter(), Counter()
    wide = Counter()
    assert len(cases) == len(set(t[2:] for t in cases)) == 100
    with (folder/'scores.csv').open() as f:
        rows = csv.reader(f)
        assert next(rows) == 'id branch digit raw pos neg one two q'.split()
        for i, (left, right, x, y) in enumerate(cases):
            assert calculate(*left.split()) == x and calculate(x, *right.split()) == y
            table = {}
            for branch in range(-1, 10):
                for d in DIGITS:
                    row = next(rows)
                    assert list(map(int,row[:3])) == [i, branch, d]
                    values = tuple(map(float,row[3:]))
                    assert len(values) == 6 and all(math.isfinite(v) and v <= 0 for v in values[:5])
                    assert 0 < values[-1] <= 1
                    if branch >= 0:
                        assert values[-1] == table[-1, d][-1]
                    # Each completed trace has 16 tokens, four standalone
                    # spaces before digits and two "=" + space prefixes.
                    q = (total[d]+1/49152)/(16*i+1)
                    q = (space[d]+10*q)/(4*i+10)
                    q = (equals[d]+10*q)/(2*i+10)
                    assert math.isclose(values[-1], q, rel_tol=1e-13)
                    table[branch, d] = values
            record = [i, f'({left}) {right}', x, y]
            for m in MODES:
                a, b = decode(table, m)
                correct[m].append(b == y)
                both[m] += (a, b) == (x, y)
                record.append(f'{a}/{b}')
            a, b = decode(table, 'raw')
            total.update([int(left[0]), int(left[-1]), a, a, int(right[-1]), b])
            space.update([int(left[-1]), a, int(right[-1]), b])
            equals.update([a, b])
            for mode in ('raw', 'memory'):
                wide[mode] += decode(table, mode, 10)[1] == y
            writer.writerow(record)
        assert next(rows, None) is None
    h = correct['hybrid']
    print('method final both hybrid_wins hybrid_losses')
    for m, c in correct.items():
        print(m, sum(c), both[m], sum(a>b for a,b in zip(h,c)), sum(a<b for a,b in zip(h,c)))
    print('primary', all(sum(h)>sum(correct[m]) for m in ('raw','memory','contrast','neutral_memory')))
    print('exploratory width 10', dict(wide))
    return stream.getvalue()


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    output = report(folder)
    path = folder/'predictions.csv'
    if sys.argv[2:] == ['--write']:
        with path.open('x') as f:
            f.write(output)
    else:
        assert path.read_text() == output
