import csv
import math
import sys
from itertools import product

books = ['1342','1661','13951','13846']
with open(sys.argv[1]) as f:
    rows = list(csv.DictReader(f))
data = {}
for r in rows:
    n = int(r['group'])
    data[r['book'],n,int(r['head'])] = r
    assert all(0<=float(x)<math.inf for x in r.values())
    assert float(r['energy'])>0 and float(r['mass_gap'])<=1
    assert math.isclose(float(r['fixed']),float(r['optimal'])+float(r['excess']),
                        abs_tol=1e-10,rel_tol=1e-10)
    if n==1:
        assert max(float(r[x]) for x in ['causal','fixed','optimal','excess','mass_gap'])<1e-18
assert len(rows)==len(data) and set(data)==set(product(books,[1,2,4,8],range(9)))


def relative(group,field):
    return math.sqrt(sum(float(r[field]) for r in group)/sum(float(r['energy']) for r in group))


for n in [2,4,8]:
    part = [r for r in rows if int(r['group'])==n]
    saved = (128-128//n)*352/sum(range(385,513))
    worst = max(relative([r],'causal') for r in part)
    per_book = [relative([r for r in part if r['book']==book],'causal') for book in books]
    print('group',n,'saved %, causal %, fixed %, optimal %, worst head %',
          *(round(100*x,3) for x in (saved,relative(part,'causal'),relative(part,'fixed'),
                                    relative(part,'optimal'),worst)))
    print('by book %',*[round(100*x,3) for x in per_book],
          'retain',saved>=.1 and worst<=.05 and max(per_book)<=.01)
