"""Generate the Lean dependency views and the measured attention heatmap."""
import csv
import sys
from pathlib import Path
from statistics import median
from check import check_mass


def emit(name, content):
    path = Path(name)
    if '--check' in sys.argv:
        assert path.read_text() == content, name
    else:
        path.write_text(content)


with open('edges.csv') as f:
    edges = [(b.split('.')[-1],a.split('.')[-1]) for a,b in csv.reader(f)]
doc = """# Du code Lean aux preuves

[Extract.lean](Extract.lean) relève les constantes référencées dans les types
et les corps de 30 déclarations. Chaque vue conserve toutes les arêtes directes
entre les noms affichés. La flèche va de la dépendance vers son utilisateur,
à l'inverse des colonnes de [edges.csv](edges.csv). Le vert signale les
déclarations de PRNG.FiniteLaw. Une flèche indique une référence vérifiée
par inspection du terme Lean. Elle ne mesure ni coût ni influence numérique.
"""
for title, names in [
    ('Prédiction','Law softmax weights expectation attend row block trunk logits predict nll ffn'),
    ('Causalité','row block weights visible_positive row_causal stack_causal predict predict_causal'),
    ('Sélection','row selected block selected_exact selected_loss expectation expectation_map'),
    ('Stabilité locale','Law expectation tv expectation_tv_bound value_stability drop_bound')]:
    nodes = names.split()
    doc += f'\n## {title}\n\n```mermaid\nflowchart TD\n'
    for a,b in edges:
        if a in nodes and b in nodes:
            doc += f'  {a} --> {b}\n'
    for node in nodes:
        if node in 'Law expectation expectation_map tv expectation_tv_bound'.split():
            doc += f'  style {node} fill:#bcead9,color:#12352c\n'
    doc += '```\n'
emit('Graph.md',doc)
data = check_mass(Path('results'))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 470" width="640" height="470">',
       '<title>Masse médiane retirée par tête du dernier bloc</title>',
       '<rect width="640" height="470" fill="#f3f7fa"/>',
       '<g font-family="sans-serif" text-anchor="middle" fill="#123452">',
       '<text x="320" y="30" font-size="19" font-weight="bold">Attention portée au début de la séquence</text>',
       '<text x="320" y="54" font-size="14">Médiane sur 128 requêtes · bloc 30 · un extrait de 512 tokens</text>']
for i,title in enumerate(['Tête','1er token','128 premiers','384 premiers']):
    svg.append(f'<text x="{80+160*i}" y="84">{title}</text>')
for h in range(9):
    y = 96+h*38
    svg.append(f'<text x="80" y="{y+22}">{h}</text>')
    for i,c in enumerate([1,128,384]):
        m = median(data[c,h,t] for t in range(384,512))
        color = '#%02x%02x%02x' % tuple(round(a+(b-a)*m) for a,b in zip((226,243,241),(6,58,98)))
        ink = 'white' if m>.54 else '#102434'
        x = 240+i*160
        label = f'{100*m:.1f} %'.replace('.',',')
        svg.append(f'<rect x="{x-76}" y="{y}" width="152" height="34" rx="4" fill="{color}"/>')
        svg.append(f'<text x="{x}" y="{y+22}" fill="{ink}">{label}</text>')
svg += ['<text x="320" y="456" font-size="13">Du clair au foncé · de 0 à 100 % de la masse d’attention</text>','</g></svg>']
emit('mass.svg','\n'.join(svg)+'\n')
