"""Two independent passages, same axes. Top row shows NLL gains, bottom row weights."""
from check import Path,series,sys,MODES
import math

folder = Path(sys.argv[1])
stats = [series(folder,s,False) for s in (601,701)]
colors = ['#1b577d','#c96516','#00805b','#884290']
names = ['Fixe','Extinction','Adaptatif','Combiné']
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="860" height="630" viewBox="0 0 860 630">',
       '<title>LM-22 · évolution des gains et coefficients de correction</title>',
       '<rect width="860" height="630" fill="#f3f7fa"/>',
       '<g font-family="sans-serif" fill="#163048" font-size="14" text-anchor="middle">']
def label(x,y,t,size=14):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{t}</text>')
def line(x,y,w,c):
    svg.append(f'<path d="M{x} {y}h{w}" stroke="{c}"/>')
label(430,30,'Gain moyen face au témoin dense · nats par octet',20)
label(430,54,'Une valeur positive indique une perte plus faible sur le texte réservé',14)
for i,(c,name) in enumerate(zip(colors,names)):
    x = 138+185*i
    svg.append(f'<path d="M{x-62} 82h22" stroke="{c}" stroke-width="4"/>')
    label(x+12,87,name)
vals = [v for s in stats for g,w in s.values() for v in g]
low = min(-1,math.floor(min(vals)*100))
high = max(2,math.ceil(max(vals)*100))
for j,s in enumerate(stats):
    x = 78+420*j
    label(x+162,119,['Série 1 · 8 paires','Série 2 · 8 paires'][j],16)
    for k in (0,1):
        base = [334,566][k]
        top = [138,427][k]
        lo,hi = [(low,high),(0,4)][k]
        def y(v):
            return base-(base-top)*(v-lo)/(hi-lo)
        for t in range(lo,hi+1):
            line(x,y(t),320,'#819aaa' if t==0 else '#d3e1e9')
            label(x-31,y(t)+4,f'{t/(100 if k==0 else 4):.2f}'.replace('.',','),12)
        for t in [1,4,8,12,16]:
            label(x+20*t,base+20,t*64,12)
        for i,m in enumerate(MODES[1:]):
            pts = ' '.join(f'{x+20*t},{y(v*(100 if k==0 else 4)):.2f}' for t,v in enumerate(s[m][k],1))
            dash = 'stroke-dasharray="6 3"' if i in (0,1) else ''
            svg.append(f'<polyline points="{pts}" fill="none" stroke="{colors[i]}" stroke-width="2.5" {dash}/>')
label(430,400,'Coefficient moyen sur les 64 derniers pas',18)
label(430,613,'Nombre de mises à jour',14)
svg += ['</g></svg>']
file = Path(__file__).with_name('curves.svg')
content = '\n'.join(svg)+'\n'
if '--check' in sys.argv:
    assert file.read_text()==content
else:
    file.write_text(content)
