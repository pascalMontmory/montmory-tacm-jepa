"""Recompute the fine-mask schedules and the figure from disjoint gradient energies."""
import csv
import sys
from pathlib import Path
import numpy as np

books = ['1342','1661','13951','13846']
folder = Path(sys.argv[1])
raw = np.load(folder/'fine.npy',allow_pickle=False)
assert raw.shape==(8,46081) and np.isfinite(raw).all() and (raw>=0).all()
total,g = raw[:,0:1],raw[:,1:]
assert (total>g.sum(1,keepdims=True)).all()
with open(folder/'calibration.csv') as f:
    rows = list(csv.DictReader(f))
for i,b in enumerate(books):
    for mlp in (False,True):
        check = sum(float(r['energy']) for r in rows if r['book']==b and
                    (not mlp or '.mlp.' in r['name']))
        np.testing.assert_allclose(check,g[i].sum() if mlp else total[i,0],rtol=1e-6)
order = np.argsort(g[:4].mean(0),kind='stable')
def cumulative(a):
    return np.sqrt(np.column_stack((np.zeros(8),a.cumsum(1)))/total)*100
fixed = cumulative(g[:,order])
oracle = cumulative(np.sort(g,axis=1))
assert (oracle<=fixed+1e-9).all()
n = int((fixed[:4].max(0)<=1).sum()-1)
print('frozen budget',n,'of 46080, MLP multiplications %',100*n/138240)
for i,b in enumerate(books,4):
    limit = (oracle[i]<=1).sum()-1
    print(b,'error at 4608 %, calibrated %, best count, best MLP %',
          round(fixed[i,4608],4),round(fixed[i,n],4),limit,round(100*limit/138240,4))

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="730" height="420" viewBox="0 0 730 420">',
       '<title>Erreur relative de gradient selon la fraction masquée</title>',
       '<rect width="730" height="420" fill="#f3f7fa"/>',
       '<g font-family="sans-serif" fill="#17344e" font-size="14" text-anchor="middle">',
       '<text x="365" y="32" font-size="20" font-weight="bold">Gel des gradients par canal SwiGLU</text>',
       '<text x="365" y="57">Erreur L2 maximale sur les quatre nouveaux passages</text>']
top = max(2,int(np.ceil(fixed[4:,4608].max())))
for pct in range(top+1):
    y = 325-225*pct/top
    svg.append(f'<path d="M75 {y}h600" stroke="#c6d6df"/><text x="45" y="{y+5}">{pct} %</text>')
for i in range(0,11,2):
    svg.append(f'<text x="{75+i*60}" y="348">{i} %</text>')
for arr,color,label,x in [(fixed,'#a33d30','Choix sur calibration',210),(oracle,'#007669','Choix après calcul dense',495)]:
    pts = ' '.join(f'{75+600*j/4608:.2f},{325-225*arr[4:,j].max()/top:.2f}' for j in range(0,4609,12))
    svg.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="3" fill="none"/>')
    svg.append(f'<text x="{x}" y="87" fill="{color}" font-weight="bold">{label}</text>')
svg += [f'<path d="M75 {325-225/top}h600" stroke="#17344e" stroke-dasharray="6 4"/>',
        '<text x="375" y="386">Part des canaux dont les gradients de poids sont masqués</text>','</g></svg>']
file = folder/'curve.svg' if '--local' in sys.argv else Path(__file__).with_name('curve.svg')
content = '\n'.join(svg)+'\n'
if '--check' in sys.argv:
    assert file.read_text()==content
else:
    file.write_text(content)
