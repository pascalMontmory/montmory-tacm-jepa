import csv
import sys
from pathlib import Path
import numpy as np
from run import data, label, predict, spectral


def verify(folder):
    with (folder/'results.csv').open() as f:
        rows = list(csv.DictReader(f))
    with (folder/'mse.csv').open() as f:
        mse = list(csv.DictReader(f))
    assert [int(r['seed']) for r in mse] == list(range(5))
    sets = data()
    assert all(int(r[str(k)]) == len(v) for r in mse for k,v in sets.items())
    expected = [('svd', r, -1) for r in (2,4,5,8)]
    expected += [(kind,5,k) for kind in ('bilinear','gru') for k in range(5)]
    assert [(r['method'],int(r['cap']),int(r['seed'])) for r in rows] == expected
    labels = {s: label(s) for s in sets['train']}
    assert len(labels) == 255 and max(map(len, labels)) == 7
    for row in rows:
        assert float(row['seconds']) > 0
        for key, strings in sets.items():
            assert 0 <= int(row[str(key)]) <= len(strings)
        if row['method'] != 'svd':
            continue
        model = spectral(labels, int(row['cap']))
        assert sum(a.size for a in model) == int(row['parameters'])
        if int(row['cap']) < 5:
            # Singular value ties can rotate a truncated subspace across BLAS builds.
            continue
        for key, strings in sets.items():
            outputs = predict(model, strings)
            np.testing.assert_allclose(outputs, np.eye(5)[list(map(label, strings))], atol=1e-10, rtol=0)
            assert int(row[str(key)]) == len(strings)

    with np.load(folder/'model.npz', allow_pickle=False) as archive:
        h, a, w = [archive[k] for k in ('initial','tensor','read')]
    assert h.shape == (5,) and a.shape == (2,5,5) and w.shape == (5,5)
    # In the output basis, a row of the transition gives the next class.
    matrices = np.linalg.solve(w, a @ w)
    exact = np.eye(5)[[(2*np.arange(5)+b)%5 for b in (0,1)]]
    err = max(abs(h @ w-np.eye(5)[0]).max(), abs(matrices-exact).max())
    print('max transition / initial error',err)
    assert err < 1e-12
    np.testing.assert_array_equal(np.rint(matrices), exact)
    print('next states', matrices.argmax(2).T.tolist())
    for method in ('bilinear','gru'):
        group = [r for r in rows if r['method']==method]
        print(method, 'mean %', [round(np.mean([int(r[str(k)]) for r in group])*100/len(v),2)
                                   for k,v in sets.items()])
        print('median seconds',np.median([float(r['seconds']) for r in group]))


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
