"""Validate the selection grid and aggregate held-out losses without NumPy."""
import csv
import math
import sys
from pathlib import Path
from collections import defaultdict


def report(folder):
    def read(name):
        with (folder/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))
    valid,blocks = defaultdict(list),defaultdict(list)
    for r in read('validation'):
        valid[r['book'],r['method']].append(r)
    for r in read('blocks'):
        blocks[r['book'],r['method']].append(r)
    matched = {r['book']:r for r in read('matched')}
    methods = ('uni','bi','tri','five','spectral','hybrid','matched')
    totals = dict.fromkeys(methods,0.)
    tests = read('test')
    assert len(tests)==24
    nbytes = negative = fallback = 0
    scores = {}
    for book in ('1342.txt','13846.txt','13951.txt','1661.txt'):
        m = matched[book]
        count = int(m['bytes'])
        nbytes += count
        scores[book] = s = {'matched':float(m['matched'])}
        for r in tests:
            if r['book']!=book:
                continue
            method = r['method']
            assert method not in s and int(r['bytes'])==count
            n = int(r['train'])+int(r['validation'])+count
            assert int(r['train'])==8*n//10 and n-count==9*n//10
            pos,bits = 0,0.
            for part in blocks.pop((book,method)):
                assert int(part['offset'])==pos and int(part['bytes'])==min(1024,count-pos)
                pos += int(part['bytes'])
                bits += float(part['bits'])
            assert pos==count and math.isclose(bits/count,float(r['bpb']),rel_tol=1e-12)
            s[method] = bits/count
            if method in ('spectral','hybrid'):
                rows = valid.pop((book,method))
                def key(x):
                    return int(x['rank']),int(x['context']),float(x['weight'])
                weights = [.99] if method=='spectral' else [.1,.5,.9,.99]
                assert sorted(key(x) for x in rows)==[(k,d,w) for k in (8,16,32,64)
                                                      for d in (2,4,8) for w in weights]
                assert all(x['bytes']==r['validation'] for x in rows)
                assert key(r)==min((float(x['bpb']),key(x)) for x in rows)[1]
                if method=='spectral':
                    negative += int(r['negatives'])
                    fallback += int(r['fallback'])
        assert math.isclose(s['tri'],float(m['tri']))
        for method in methods:
            totals[method] += count*s[method]
        print(book,*(round(s[k],4) for k in methods))
    assert not valid and not blocks
    print(nbytes,{k:round(v/nbytes,5) for k,v in totals.items()})
    print('negative %',100*negative/(256*nbytes),'fallback',fallback)
    for a,b in [('spectral','uni'),('hybrid','tri'),('matched','tri')]:
        print(a,b,sum(s[a]<s[b] for s in scores.values()),'of 4')


if __name__ == '__main__':
    report(Path(sys.argv[1]))
