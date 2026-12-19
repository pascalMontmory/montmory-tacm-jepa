import csv
import math
import sys
from pathlib import Path


def check(folder):
    with open(folder/'tail.csv') as f:
        rows = list(csv.DictReader(f))
    with open(folder/'books.csv') as f:
        sizes = {r['book']:int(r['test']) for r in csv.DictReader(f)}
    with open(folder/'summary.csv') as f:
        weights = {r['book']:float(r['weights']) for r in csv.DictReader(f) if r['mode']=='mix'}
    assert len(rows) == 40
    methods = ('raw','global','mix','other','table')
    for book, size in sizes.items():
        tail = [r for r in rows if r['book']==book]
        assert size-5*257 >= 10*257
        assert [(int(r['start']),int(r['offset']),int(r['n'])) for r in tail] == [
            (start,i,n) for start in range(size-5*257,size,257) for i,n in ((0,64),(64,192))]
        for r in tail:
            assert all(0 < float(r[k]) < math.inf for k in methods)
            for k in ('mix','other'):
                assert float(r[k]) <= float(r['raw'])-int(r['n'])*math.log1p(-weights[book])+1e-8
        # Sensitivity to end matter, including the Verne Gutenberg line.
        gap = sum(float(r['mix'])-float(r['raw']) for r in tail[:-2])/(4*256)
        print(book, 'without final block, mix reduction %', round(100*(1-math.exp(gap)),3))
        for offset in (0,64):
            sample = [r for r in tail if int(r['offset'])>=offset]
            pp = {k:math.exp(sum(float(r[k]) for r in sample)/(5*(256-offset))) for k in methods}
            print(book, offset, {k:round(p,4) for k,p in pp.items()},
                  'mix reduction %', round(100*(1-pp['mix']/pp['raw']),3))


if __name__ == '__main__':
    check(Path(sys.argv[1]))
