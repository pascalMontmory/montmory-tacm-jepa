"""Query a fitted model without the reference relation or its labels."""
import argparse
import csv
from pathlib import Path


def solve(code, start, word, end):
    edges = list(map(int, code))
    for s in range(5) if start == '?' else [int(start)]:
        for w in (format(i,'08b') for i in range(256)) if word == '?' else [word]:
            state = s
            for b in w:
                state = edges[2*state+int(b)]
            if end == '?' or int(end) == state:
                yield (str(s),w,str(state))[(start,word,end).index('?')]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task', choices=['mod5','merge'])
    parser.add_argument('start', choices=list('01234?'))
    parser.add_argument('word')
    parser.add_argument('end', choices=list('01234?'))
    parser.add_argument('--seed', type=int, default=4100)
    parser.add_argument('--n', type=int, choices=[64,128], default=128)
    args = parser.parse_args()
    triple = args.start,args.word,args.end
    if triple.count('?') != 1 or (args.word != '?' and
                                 (len(args.word) != 8 or set(args.word)-set('01'))):
        parser.error('Supply one ? and an eight-bit word if known.')
    with Path(__file__).with_name('holdout.csv').open() as f:
        codes = {r['transitions'] for r in csv.DictReader(f)
                 if r['task']==args.task and r['method']=='spectral'
                 and int(r['seed'])==args.seed and int(r['n'])==args.n}
    if len(codes)!=1:
        parser.error('Expected one model. Choose seed 4100 to 4199.')
    print(list(solve(codes.pop(),*triple)))
