"""Recompute paired losses and storage statistics using the standard library."""
import csv
import math
from pathlib import Path
import sys

BOOKS = ('1342','13846','13951','1661','tacm-lm01','lm02-fr','lm06-alice','lm06-verne')
MODES = ('full','pruned','merged','spectral')
DEPTHS = (1,2,4,8,16)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def report(folder):
    compact = {r['book']:r for r in read(folder/'compact.csv')}
    assert set(compact)==set(BOOKS)
    loss,size,nrows,protos,nt = {},{},{},{},{}
    for b in BOOKS:
        scores = read(folder/(b+'.csv'))
        assert len(scores)==20
        size[b,'compact'] = int(compact[b]['bytes'])
        ref = [r for r in read(Path(__file__).resolve().parents[1]/'mt11/results'/(b+'-blocks.csv'))
               if r['model']=='spectral_local']
        nt[b] = sum(int(r['targets']) for r in ref)
        loss[b,'mt11',16] = math.fsum(float(r['bits']) for r in ref)/nt[b]
        for m in MODES:
            group = [r for r in scores if r['mode']==m]
            assert [int(r['depth']) for r in group]==list(DEPTHS)
            assert len({(r['bytes'],r['suffixes'],r['prototypes']) for r in group})==1
            size[b,m] = int(group[0]['bytes'])
            nrows[b,m] = int(group[0]['suffixes'])
            protos[b,m] = int(group[0]['prototypes'])
            assert 0<protos[b,m]<=nrows[b,m]
            for d,r in zip(DEPTHS,group):
                assert int(r['targets'])==nt[b] and 0<=float(r['max_error'])<1e-12
                loss[b,m,d] = float(r['bits'])/nt[b]
                assert 0<loss[b,m,d]<math.inf
        assert nrows[b,'pruned']==nrows[b,'merged']==nrows[b,'spectral']
        assert protos[b,'merged']==protos[b,'spectral']
        assert size[b,'pruned']-size[b,'compact']==4*int(compact[b]['single'])-192
        assert all(abs(loss[b,'pruned',d]-loss[b,'merged',d])<1e-12 for d in DEPTHS)
        print(b,*(round(loss[b,m,16],7) for m in (*MODES,'mt11')),
              *(size[b,m] for m in (*MODES,'compact')))
    for group in (BOOKS[:4],BOOKS[4:],BOOKS):
        count = sum(nt[b] for b in group)
        print('targets',count)
        for m in (*MODES,'mt11'):
            print(m,*(round(sum(loss[b,m,d]*nt[b] for b in group)/count,7)
                      for d in ((16,) if m=='mt11' else DEPTHS)))
    for m in MODES:
        print(m,'keys',sum(nrows[b,m] for b in BOOKS),'rows',sum(protos[b,m] for b in BOOKS))
    for m in (*MODES,'compact'):
        print(m,'bytes',sum(size[b,m] for b in BOOKS))
    print('single',sum(int(r['single']) for r in compact.values()))
    for a,c in [('merged','full'),('spectral','merged'),('merged','mt11')]:
        print(a,'wins vs',c,sum(loss[b,a,16]<loss[b,c,16] for b in BOOKS))
    print('primary',all(size[b,'merged']<size[b,'full'] and
                        loss[b,'merged',16]<=loss[b,'full',16]+.01 for b in BOOKS))


if __name__ == '__main__':
    report(Path(sys.argv[1]))
