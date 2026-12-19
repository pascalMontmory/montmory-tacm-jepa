import csv
import json
import math
import sys
from pathlib import Path
from schedule import select,BOOKS

folder = Path(sys.argv[1])
plan,data = select(folder)
assert plan==json.loads((folder/'plan.json').read_text())
count = sum(map(len,plan.values()))
print('heads',count,'layers',sum(bool(x) for x in plan.values()))
for name,saved in [('lm13',160),('stack',64*count)]:
    print(name,'QK+AV saved %',100*352*saved/(30*9*2*sum(range(1,513))))
with open(folder/'gradients.csv') as f:
    rows = list(csv.DictReader(f))
assert len(rows)==4*3*272
for book in BOOKS:
    reference = None
    for mode in ('control','lm13','stack'):
        subset = [r for r in rows if r['book']==book and r['mode']==mode]
        assert len(set(r['name'] for r in subset))==len(subset)==272
        assert sum(int(r['numel']) for r in subset)==134515008
        assert len(set((r['ref_loss'],r['loss']) for r in subset))==1
        ref = [(r['name'],r['numel'],r['ref_norm'],r['ref_loss']) for r in subset]
        if reference is None:
            reference = ref
        assert ref==reference
        gap = float(subset[0]['loss'])-float(subset[0]['ref_loss'])
        rel = math.sqrt(sum(float(r['error_norm'])**2 for r in subset)/
                        sum(float(r['ref_norm'])**2 for r in subset))
        assert math.isfinite(gap) and math.isfinite(rel)
        if mode=='control':
            assert abs(gap)<=1e-5 and rel<=1e-4
        print(book,mode,'loss delta',round(gap,8),'gradient %',round(100*rel,6),
              'passes',abs(gap)<=.001 and rel<=.01)
        if mode!='control':
            # Post hoc attribution of squared error by parameter tensor.
            peak = max(subset,key=lambda r:float(r['error_norm']))
            share = float(peak['error_norm'])**2/sum(float(r['error_norm'])**2 for r in subset)
            print('largest contribution',peak['name'],round(100*share,2),'%')
