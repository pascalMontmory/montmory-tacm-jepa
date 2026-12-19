"""Exploratory enumeration on the same four excerpts. No held-out claims."""
import csv
from check import books, data, product, relative
from pathlib import Path
import math
import sys

def search(field):
    # Per-head threshold must hold on every book, even for the ideal control.
    options = [[n for n in (1,2,4,8) if all(relative([data[b,n,h]],field)<=.05
                                            for b in books)] for h in range(9)]
    feasible = []
    for sizes in product(*options):
        err = [relative([data[b,n,h] for h,n in enumerate(sizes)],field) for b in books]
        if max(err)<=.01:
            gain = sum((128-128//n)*352 for n in sizes)/(2*9*sum(range(385,513)))
            feasible.append((gain,-max(err),sizes,err))
    gain,_,sizes,err = max(feasible)
    print(field,sizes,'QK+AV saved %',round(100*gain,4),'errors %',*[round(100*x,4) for x in err])


for field in ('fixed','optimal'):
    search(field)

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="650" height="463" viewBox="0 0 650 463">',
       '<title>Erreur relative des sorties par tête pour des groupes de deux</title>',
       '<rect width="650" height="463" fill="#f3f7fa"/>',
       '<g font-family="sans-serif" text-anchor="middle" fill="#142e49">',
       '<text x="325" y="31" font-size="20" font-weight="bold">Erreur relative par tête · groupes de deux</text>',
       '<text x="325" y="57" font-size="14">Bloc 30 · quatre extraits réunis · norme L2</text>']
for i,title in enumerate(['Tête','Partage complet','Masse exacte','Minimum à masse fixe']):
    svg.append(f'<text x="{[45,168,348,539][i]}" y="92" font-size="15">{title}</text>')
for h in range(9):
    y = 103+39*h
    svg.append(f'<text x="45" y="{y+22}">{h}</text>')
    for x,k in zip([168,348,539],['causal','fixed','optimal']):
        e = relative([data[b,2,h] for b in books],k)
        color = '#%02x%02x%02x' % tuple(round(a+(b-a)*math.sqrt(min(e/.5,1)))
                                      for a,b in zip((235,248,247),(12,53,95)))
        ink = 'white' if e>.15 else '#102434'
        label = f'{100*e:.2f} %'.replace('.',',')
        svg.append(f'<rect x="{x-85}" y="{y}" width="170" height="34" rx="4" fill="{color}"/>')
        svg.append(f'<text x="{x}" y="{y+22}" fill="{ink}">{label}</text>')
svg += ['</g></svg>']
out = Path(__file__).with_name('heads.svg')
content = '\n'.join(svg)+'\n'
if '--check' in sys.argv:
    assert out.read_text()==content
else:
    out.write_text(content)

with open(sys.argv[2]) as f:
    rows = list(csv.DictReader(f))
assert len(rows)==36 and {(r['book'],int(r['head'])) for r in rows}==set(product(books,range(9)))
for r in rows:
    n = {3:2,4:4}.get(int(r['head']),1)
    assert int(r['group'])==n
    assert 0<float(r['energy'])<math.inf and 0<=float(r['error'])<math.inf
    if n==1:
        assert float(r['error'])==0
for b in books:
    part = [r for r in rows if r['book']==b]
    total = relative(part,'error')
    worst = max(relative([r],'error') for r in part)
    print(b,'adjacent total %, worst %',round(100*total,4),round(100*worst,4),
          'passes error thresholds',total<=.01 and worst<=.05)
