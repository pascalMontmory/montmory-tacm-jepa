"""Fixed-budget paired gains, one point per training seed."""
from check import Path,mean,sys,series
import math
folder = Path(sys.argv[1])
data = [series(folder,s,False) for s in (801,901)]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="780" height="420" viewBox="0 0 780 420">',
       '<title>LM-23 · gain contre le témoin dense par paire</title>',
       '<rect width="780" height="420" fill="#f3f7fa"/>',
       '<g font-family="sans-serif" fill="#14374a" text-anchor="middle" font-size="14">']
def label(x,y,t,size=14):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{t}</text>')
label(390,32,'Gain à temps CPU égal · petit Transformer',21)
label(390,58,'Un point par graine, un losange par moyenne · à droite de zéro, la correction améliore la perte')
values = [d for s in data for ds in s.values() for d in ds]
lo = min(-1,math.floor(min(values)*100))
hi = max(2,math.ceil(max(values)*100))
def x(v):
    return 183+555*(v*100-lo)/(hi-lo)
for k in range(lo,hi+1):
    if k%2 and k!=1:
        continue
    line = {0:'#15374a',1:'#b95728'}.get(k,'#ccdae3')
    svg.append(f'<path d="M{x(k/100)} 78v272" stroke="{line}" stroke-dasharray="4 3"/>')
    label(x(k/100),372,f'{k/100:.2f}'.replace('.',','),12)
for i,s in enumerate(data):
    for j,(b,m) in enumerate([(2,'fixed'),(2,'adaptive'),(4,'fixed'),(4,'adaptive')]):
        y = 93+139*i+34*j
        color = '#146e65' if m=='fixed' else '#4c5398'
        label(84,y+5,f'S{i+1} · {b} s · '+('fixe' if m=='fixed' else 'adaptatif'))
        for p,v in enumerate(s[b,m]):
            svg.append(f'<circle cx="{x(v):.2f}" cy="{y+2*p-7}" r="3.6" fill="{color}" opacity="0.72"/>')
        svg.append(f'<path d="M{x(mean(s[b,m])):.2f} {y-8}l7 8 -7 8 -7 -8Z" fill="{color}" stroke="white"/>')
label(461,403,'Nats par octet · seuil de gain moyen en orange')
svg += ['</g></svg>']
file = Path(__file__).with_name('pairs.svg')
content = '\n'.join(svg)+'\n'
if '--check' in sys.argv:
    assert file.read_text()==content
else:
    file.write_text(content)
