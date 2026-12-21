import csv
import sys
from pathlib import Path


def report(path):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 300
    for n in (26,64,128,191,255):
        for method in ('stream','batch','completion'):
            group = [r for r in rows if r['method']==method and int(r['n'])==n]
            assert [int(r['seed']) for r in group] == list(range(2700,2720))
            sizes = [255-n,256,1024,1024,1024]
            counts = [[int(r[k]) for k in ('hidden','hits8','hits16','hits32','hits64')] for r in group]
            for r, hits in zip(group,counts):
                assert all(0 <= h <= d for h,d in zip(hits,sizes))
                assert int(r['success']) == all(100*h>=99*d for h,d in zip(hits[1:],sizes[1:]))
                if n == 255:
                    assert hits == sizes and int(r['rank']) == 5
            print(n, method, *[round(5*sum(c)/d,2) if d else '-' for c,d in zip(zip(*counts),sizes)],
                  sum(int(r['success']) for r in group), sum(int(r['disagreements']) for r in group))


if __name__ == '__main__':
    report(Path(sys.argv[1]))


def discrete_report(path, seeds, sizes):
    with path.open() as f:
        rows = list(csv.DictReader(f))
    assert [(int(r['seed']), int(r['n'])) for r in rows] == [(s,n) for s in seeds for n in sizes]
    for n in sizes:
        group = [r for r in rows if int(r['n'])==n]
        for r in group:
            assert int(r['exact']) == (int(r['initial'])==0 and int(r['edges'])==10)
            if int(r['exact']):
                assert [int(r['hits'+k]) for k in ('8','16','32','64')] == [256,1024,1024,1024]
        print(path.name,n,sum(int(r['exact']) for r in group),len(group),
              100*sum(int(r['hits64']) for r in group)/(1024*len(group)))


if __name__ == '__main__':
    root = Path(sys.argv[1]).parent
    discrete_report(root/'discrete.csv',range(2700,2720),(26,64,128,191,255))
    discrete_report(root/'holdout.csv',range(3000,3100),(64,))
