from pathlib import Path
import math
import sys
from schedule import select, BOOKS

plan,data = select(Path(sys.argv[1]))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="465" viewBox="0 0 760 465">',
       '<title>Effet local du partage par paires sur les 270 têtes</title>',
       '<rect width="760" height="465" fill="#f3f7fa"/>',
       '<g font-family="sans-serif" text-anchor="middle" fill="#15384c" font-size="14">',
       '<text x="380" y="32" font-size="20" font-weight="bold">Partage des valeurs · 30 blocs de SmolLM2</text>',
       '<text x="380" y="58">Erreur L2 maximale par tête sur quatre extraits, avant projection</text>']
colors = ['#047563','#a6d9cd','#f5cd80','#d98257','#943650']
for j,label in enumerate(['Sélection','≤ 5 % hors sélection','5 à 10 %','10 à 20 %','> 20 %']):
    x = [70,216,375,510,649][j]
    svg.append(f'<rect x="{x-13}" y="391" width="26" height="17" rx="3" fill="{colors[j]}"/>')
    svg.append(f'<text x="{x}" y="432">{label}</text>')
for i in range(30):
    x = 68+22*i
    svg.append(f'<text x="{x}" y="96" font-size="12">{i+1}</text>')
    for h in range(9):
        y = 116+28*h
        e = max(math.sqrt(data[b,i,h][1]/data[b,i,h][0]) for b in BOOKS)
        color = colors[0 if h in plan[str(i)] else 1+sum(e>t for t in (.05,.1,.2))]
        if i==0:
            svg.append(f'<text x="36" y="{y+5}">{h}</text>')
        svg.append(f'<rect x="{x-10}" y="{y-11}" width="20" height="24" rx="3" fill="{color}"><title>Bloc {i+1}, tête {h}, {100*e:.2f} %</title></rect>')
svg += ['</g></svg>']
file = Path(__file__).with_name('map.svg')
content = '\n'.join(svg)+'\n'
if '--check' in sys.argv:
    assert file.read_text()==content
else:
    file.write_text(content)
