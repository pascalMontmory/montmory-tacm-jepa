"""Per-seed held-out differences and mean, supplementary long runs."""
from check import Path,mean,horizon,sys

history = horizon(Path(sys.argv[1]))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="790" height="465" viewBox="0 0 790 465">',
       '<title>LM-21 · gain de perte sur les passages réservés à 1 024 pas</title>',
       '<rect width="790" height="465" fill="#f3f7fa"/>',
       '<g font-family="sans-serif" fill="#163048" font-size="14" text-anchor="middle">',
       '<text x="395" y="33" font-weight="bold" font-size="20">Effet de la correction sur le Transformer à poids partagés</text>',
       '<text x="395" y="59">Perte témoin moins perte corrigée en nats par octet · un gain positif favorise la correction</text>']
lo = min(-1,int(min(map(min,history))*100)-1)
hi = max(2,int(max(map(max,history))*100)+1)
def y(v):
    return 361-260*(100*v-lo)/(hi-lo)
def x(i):
    return 85+43*i
for k in range(lo,hi+1):
    if k%2 and k!=1:
        continue
    color = {0:'#253b52',1:'#a44822'}.get(k,'#ccdae3')
    label = ('%.2f'%(k/100)).replace('.',',')
    svg.append(f'<path d="M75 {y(k/100)}h665" stroke="{color}" stroke-dasharray="4 3"/>')
    svg.append(f'<text x="41" y="{y(k/100)+5}" fill="{color}">{label}</text>')
for i in [0,3,7,11,15]:
    svg.append(f'<text x="{x(i)}" y="389">{64*(i+1)}</text>')
for line in zip(*history):
    pts = ' '.join(f'{x(i)},{y(v):.2f}' for i,v in enumerate(line))
    svg.append(f'<polyline points="{pts}" stroke="#98b2c4" fill="none" stroke-width="1.5"/>')
pts = ' '.join(f'{x(i)},{y(mean(v)):.2f}' for i,v in enumerate(history))
svg.append(f'<polyline points="{pts}" stroke="#006a61" fill="none" stroke-width="4"/>')
for i,v in enumerate(history):
    svg.append(f'<circle cx="{x(i)}" cy="{y(mean(v)):.2f}" r="4" fill="#006a61"/>')
svg += ['<text x="395" y="411">Mises à jour</text>',
        '<text x="176" y="441" fill="#52778a">8 paires de trajectoires</text>',
        '<text x="404" y="441" fill="#006a61" font-weight="bold">Gain moyen</text>',
        '<text x="616" y="441" fill="#a44822">Seuil de 0,01</text>','</g></svg>']
file = Path(__file__).with_name('horizon.svg')
content = '\n'.join(svg)+'\n'
if '--check' in sys.argv:
    assert file.read_text()==content
else:
    file.write_text(content)
