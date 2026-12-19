"""Generate the primary comparison from the recorded counts."""
import csv
import sys
from pathlib import Path

with open('results.csv') as f:
    rows = list(csv.DictReader(f))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="385" viewBox="0 0 720 385">',
       '<title>Scores écartés à 1 % de masse sur quatre extraits</title>',
       '<rect width="720" height="385" fill="#f3f7fa"/>',
       '<g font-family="sans-serif" fill="#163048" font-size="15">',
       '<text x="24" y="34" font-size="21" font-weight="bold">Part des scores visibles écartés avant calcul complet</text>',
       '<text x="24" y="61">Budget de masse de 1 % · 4 extraits · 9 têtes · 128 requêtes</text>']
colors = ['#657c98','#047769']
for i,title in enumerate(['Premiers canaux','Composantes principales']):
    x = 138+i*220
    svg.append(f'<rect x="{x}" y="84" width="16" height="16" fill="{colors[i]}"/>')
    svg.append(f'<text x="{x+25}" y="98">{title}</text>')
for i,r in enumerate([8,16,32,48]):
    y = 119+i*57
    svg.append(f'<text x="24" y="{y+25}">Rang {r}</text>')
    for j,m in enumerate(['channels','pca']):
        vals = [int(a['removed']) for a in rows if a['eps']=='0.01' and a['method']==m and int(a['rank'])==r]
        assert len(vals)==36
        pct = 100*sum(vals)/(36*sum(range(385,513)))
        w = 29*pct
        label = f'{pct:.2f} %'.replace('.',',')
        svg.append(f'<rect x="138" y="{y+21*j}" width="{w:.3f}" height="17" fill="{colors[j]}"/>')
        svg.append(f'<text x="{146+w:.2f}" y="{y+14+21*j}">{label}</text>')
svg += ['<text x="24" y="365">Le coût du filtrage est compté séparément dans le tableau.</text>','</g></svg>']
path = Path('scores.svg')
content = '\n'.join(svg)+'\n'
if '--check' in sys.argv:
    assert path.read_text()==content
else:
    path.write_text(content)
