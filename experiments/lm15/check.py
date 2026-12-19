import csv
import json
import math
import sys
from pathlib import Path
from schedule import select

books = ['1342','1661','13951','13846']
modes = ['matrices','layers','moment','norm']


def check(folder):
    plan = select(folder)
    assert plan==json.loads((folder/'plan.json').read_text())
    with open(folder/'gradients.csv') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==4*4*272
    with open(folder/'calibration.csv') as f:
        cal = list(csv.DictReader(f))
    assert len(cal)==4*272
    passed = {m:True for m in modes}
    for b in books:
        baseline = {r['name']:int(r['size']) for r in cal if r['book']==b}
        assert len(baseline)==272 and sum(baseline.values())==134515008
        reference = None
        for m in modes:
            part = [r for r in rows if r['book']==b and r['mode']==m]
            assert len(part)==272 and {r['name']:int(r['size']) for r in part}==baseline
            assert len({(r['loss'],r['dense_loss']) for r in part})==1
            g = {r['name']:float(r['dense_sq']) for r in part}
            d = {r['name']:float(r['error_sq']) for r in part}
            assert all(0<=x<math.inf for x in [*g.values(),*d.values()])
            ref = (g,part[0]['dense_loss'])
            if reference is None:
                reference = ref
            assert reference==ref
            total = sum(g.values())
            rel = math.sqrt(sum(d.values())/total)
            gap = float(part[0]['loss'])-float(part[0]['dense_loss'])
            assert math.isfinite(gap)
            if m in ('matrices','layers'):
                assert gap==0 and len(set(plan[m]))==9
                assert all(d[k]==(g[k] if k in plan[m] else 0) for k in g)
            passed[m] &= abs(gap)<=.001 and rel<=.01
            print(b,m,'loss delta',round(gap,7),'gradient %',round(100*rel,4))
        energies = sorted(v for k,v in g.items() if '.mlp.' in k)
        assert len(energies)==90
        print(b,'oracle 9 %',round(100*math.sqrt(sum(energies[:9])/total),4),
              'max count at 1%',max(i for i in range(91) if sum(energies[:i])<=.0001*total))
        for tag in ['.mlp.','.self_attn.','embed_tokens','norm']:
            print(tag,round(100*sum(v for k,v in g.items() if tag in k)/total,3))
    print('retain',passed)


if __name__=='__main__':
    check(Path(sys.argv[1]))
