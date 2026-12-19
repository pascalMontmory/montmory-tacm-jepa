"""Paired held-out improvements from individual runs, in millinats per byte."""
import sys
from pathlib import Path
from statistics import mean
from check import check

series = [check('results',101),check('replication',201)]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="555" viewBox="0 0 800 555">',
       '<title>Gain de perte réservée par rapport au tirage indépendant</title>',
       '<rect width="800" height="555" fill="#f3f7fa"/>',
       '<g font-family="sans-serif" fill="#163048" font-size="14" text-anchor="middle">',
       '<text x="400" y="33" font-weight="bold" font-size="20">Gain face au tirage indépendant après 256 mises à jour</text>',
       '<text x="400" y="59">Un point par graine · le losange indique la moyenne · à droite de zéro, le modèle progresse</text>']
colors = ['#006c66','#ac481d']
for x,label,c in zip([278,527],['Première série','Réplication'],colors):
    svg.append(f'<text x="{x}" y="91" fill="{c}" font-weight="bold">{label}</text>')
scale = max(10,max(abs(v)*1000 for s in series for vs in s.values() for v in vs))
limit = (int(scale//5)+1)*5
def xpos(v):
    return 451+v*300/limit
for t in range(-limit,limit+1,5):
    x = xpos(t)
    stroke = {0:'#253b52',10:'#9a4f23'}.get(t,'#c8d6dd')
    svg.append(f'<path d="M{x} 108v366" stroke="{stroke}" stroke-dasharray="4 3"/>')
    svg.append(f'<text x="{x}" y="495">{t}</text>')
for i,m in enumerate(['lm16','lm17','equal','lm18','lm19','lm20']):
    y = 137+61*i
    label = m.upper().replace('LM','LM-') if m!='equal' else 'Quotas égaux'
    svg.append(f'<text x="73" y="{y+5}">{label}</text>')
    for j,s in enumerate(series):
        yy = y-11+22*j
        for k,v in enumerate(s[m]):
            svg.append(f'<circle cx="{xpos(v*1000):.2f}" cy="{yy+(k-3.5)*1.8:.2f}" r="3" fill="{colors[j]}" opacity="0.62"/>')
        x = xpos(1000*mean(s[m]))
        svg.append(f'<path d="M{x:.2f} {yy-7}l6 7 -6 7 -6 -7Z" stroke="white" fill="{colors[j]}"/>')
svg += ['<text x="450" y="530">Millièmes de nat par octet · seuil de gain fixé à +10</text>','</g></svg>']
file = Path('gains.svg')
content = '\n'.join(svg)+'\n'
if '--check' in sys.argv:
    assert file.read_text()==content
else:
    file.write_text(content)
