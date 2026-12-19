import csv


def select(out):
    with open(out/'channels.csv') as f:
        rows = list(csv.DictReader(f))
    scores = {(int(r['layer']),int(r['channel'])):(float(r['second']),float(r['column_sq'])) for r in rows}
    assert len(scores)==len(rows)==30*1536
    plan = {'moment':[],'norm':[]}
    for i in range(30):
        for mode in plan:
            def key(j):
                z,c = scores[i,j]
                return c*z if mode=='moment' else c
            plan[mode].append(sorted(sorted(range(1536),key=key)[:96]))
    with open(out/'calibration.csv') as f:
        rows = list(csv.DictReader(f))
    energies = {}
    for r in rows:
        k = r['name']
        if '.mlp.' in k:
            assert int(r['size'])==576*1536
            energies[k] = energies.get(k,0)+float(r['energy'])/4
    assert len(energies)==90
    plan['matrices'] = sorted(energies,key=energies.get)[:9]
    layers = [[k for k in energies if k.startswith(f'model.layers.{i}.')] for i in range(30)]
    plan['layers'] = sum(sorted(layers,key=lambda ks:sum(energies[k] for k in ks))[:3],[])
    return plan
