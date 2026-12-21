"""Audit selection, coverage and held-out losses using only standard Python."""
import csv
import math
import sys
from pathlib import Path


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def report(folder):
    books = ('1342','13846','13951','1661')
    methods = ('bytes','frequency','spectral')
    base = {r['book'][:-4]:r for r in read(Path(__file__).resolve().parents[1]/'mt06/results/test.csv')
            if r['method']=='five'}
    sizes = {b:int(base[b]['bytes']) for b in books}
    test,seen,valid = {},{},{}
    for b in books:
        test[b,'five',4] = float(base[b]['bpb'])
        grid = read(folder/(b+'-grid.csv'))
        rows = read(folder/(b+'.csv'))
        assert len(grid)==30 and len(rows)==12
        for m in methods:
            trials = [(float(r['validation']),int(r['rank']),float(r['alpha']))
                      for r in grid if r['method']==m]
            ranks = (16,32,64) if m=='spectral' else (0,)
            assert sorted((r,a) for v,r,a in trials)==[(r,a) for r in ranks for a in (.3,1,3,10,30,100)]
            score,rank,alpha = min(trials)
            records = [r for r in rows if r['method']==m]
            assert [int(r['stage']) for r in records]==[1,2,3,4]
            assert float(records[-1]['validation'])==score
            for i,r in enumerate(records,1):
                assert int(r['rank'])==rank and float(r['alpha'])==alpha
                assert int(r['targets'])==sizes[b]
                key = b,m,i
                seen[key],valid[key] = int(r['seen']),int(r['valid'])
                assert 0<=valid[key]<=seen[key]<=sizes[b]
                test[key] = float(r['test'])
                assert 0<test[key]<float('inf')
        for i in range(1,5):
            assert seen[b,'frequency',i]==seen[b,'spectral',i]
    extra = read(folder/'ablation.csv')
    assert len(extra)==24
    for r in extra:
        b,m,i = r['book'],r['method'],int(r['stage'])
        assert int(r['targets'])==sizes[b] and i in (1,3,4)
        test[b,m+'-',i] = float(r['test'])
        if i==1:
            assert math.isclose(test[b,m,i],test[b,m+'-',i],rel_tol=1e-12)
    total = sum(sizes.values())
    print('books',books,'targets',total)
    for m in ('five',*methods,'frequency-','spectral-'):
        for i in range(1,5):
            if (books[0],m,i) not in test:
                continue
            values = [test[b,m,i] for b in books]
            avg = sum(test[b,m,i]*sizes[b] for b in books)/total
            print(m,i,*(round(v,6) for v in values),'weighted',round(avg,7))
            if m in methods:
                print('coverage%, fallbacks on known',round(100*sum(seen[b,m,i] for b in books)/total,3),
                      sum(seen[b,m,i]-valid[b,m,i] for b in books))
    for m in ('five','frequency','bytes'):
        print('spectral vs',m,sum(test[b,'spectral',4]<test[b,m,4] for b in books),'of 4')
    print('exploratory vs frequency',sum(test[b,'spectral-',4]<test[b,'frequency-',4] for b in books))


def confirm(folder):
    rows = read(folder/'confirmation.csv')
    assert [r['book'] for r in rows]==[line.split()[1] for line in
        Path(__file__).with_name('extra.sha256').read_text().splitlines()]
    total = sum(int(r['targets']) for r in rows)
    print('confirmation',total)
    for m in ('five','bytes','frequency','spectral'):
        assert all(0<float(r[m])<float('inf') for r in rows)
        print(m,sum(float(r[m])*int(r['targets']) for r in rows)/total,
              'spectral wins',sum(float(r['spectral'])<float(r[m]) for r in rows))


if __name__ == '__main__':
    report(Path(sys.argv[1]))
    confirm(Path(sys.argv[1]))
