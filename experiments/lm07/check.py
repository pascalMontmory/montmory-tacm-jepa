import csv
import math
import sys
from pathlib import Path

import torch
from run import DIGEST, FAMILIES, Prior, losses

METHODS = ('raw', 'global', 'count', 'adaptive', 'mix', 'scale')


def unit():
    model = Prior([0, 1, 0, 1, 2, 0, 1], 4)
    q, n = model.rows([0, 1, 3])
    assert n.tolist() == [0, 2, 0]
    torch.testing.assert_close(q.sum(1), torch.ones(3, dtype=q.dtype))
    assert q.min() > 0
    torch.testing.assert_close(q[2], model.base)
    torch.testing.assert_close(q[1], (torch.tensor([1,0,1,0])+10*model.rows([1])[0][0])/12)
    # Context (0,1) occurs twice with a following token.
    logits = torch.tensor([[2., 1., 0., -3.], [-1., 0., 1., 2.], [1., 1., 1., 1.]])
    target = torch.tensor([2, 3, 1])
    _, out = losses(logits, target, q, n)
    p = logits.double().softmax(1)
    for family, grid in FAMILIES.items():
        for i, b in enumerate(grid):
            if family == 'product':
                prob = p*q.pow(b)
            elif family == 'scale':
                prob = p.pow(b)
            else:
                prob = p*(1-b)+q*b
            prob = prob/prob.sum(1, keepdim=True)
            torch.testing.assert_close(out[family][:, i], -prob[torch.arange(3), target].log(),
                                       atol=1e-6, rtol=1e-6)


def measure(folder):
    with open(folder/'books.csv') as f:
        books = list(csv.DictReader(f))
    assert [r['book'] for r in books] == list(DIGEST)
    data, sizes = {}, {}
    with open(folder/'grid.csv') as f:
        for r in csv.DictReader(f):
            key = (r['book'], r['split'], int(r['block']), int(r['group']))
            n = int(r['n'])
            assert 0 <= n <= 256 and sizes.setdefault(key, n) == n
            key += (r['family'], float(r['value']))
            score = float(r['loss_sum'])
            assert key not in data and 0 <= score < math.inf and (n or score == 0)
            data[key] = score
    rows = []
    expected = 0
    for meta in books:
        book = meta['book']
        blocks = {split: range(min(10, int(meta[split])//257)) for split in ('cal', 'test')}
        for split, indices in blocks.items():
            assert indices
            for i in indices:
                assert sum(sizes[book,split,i,j] for j in range(9)) == 256
                for j in range(9):
                    key = (book, split, i, j)
                    assert data[key+('product',0.)] == data[key+('mix',0.)] == data[key+('scale',1.)]
                    expected += sum(map(len, FAMILIES.values()))
        by_method = {}
        for mode in METHODS:
            family = mode if mode in ('mix','scale') else 'product'
            grid = (0.,) if mode == 'raw' else FAMILIES[family]
            span = {'adaptive':1, 'count':3}.get(mode,9)
            weights = []
            for start in range(0, 9, span):
                def calibration(b):
                    return sum(data[book,'cal',i,j,family,b] for i in blocks['cal']
                               for j in range(start, start+span))
                weights.extend([min(grid,key=calibration)]*span)
            def scores(split):
                return [sum(data[book,split,i,j,family,b] for j,b in enumerate(weights))/256
                        for i in blocks[split]]
            test = scores('test')
            cal = scores('cal')
            by_method[mode] = (sum(cal)/len(cal), test)
            nll = sum(test)/len(test)
            wins = sum(a<b for a,b in zip(test,by_method['raw'][1]))
            rows.append([book, mode, ' '.join(map(str,weights[::span])), len(test)*256,
                         sum(cal)/len(cal), nll, math.exp(nll), wins])
        assert all(by_method[b][0] <= by_method[a][0]+1e-10
                   for a,b in zip(METHODS[:3], METHODS[1:4]))
        a = by_method['adaptive'][1]
        print(book, 'adaptive wins vs global', sum(x<y for x,y in zip(a,by_method['global'][1])))
    assert len(data) == expected
    return rows


if __name__ == '__main__':
    torch.set_num_threads(1)
    unit()
    path = Path(sys.argv[1])
    rows = measure(path)
    header = ['book','mode','weights','tokens','cal_nll','test_nll','perplexity','wins_vs_raw']
    if sys.argv[2:] == ['--write']:
        with open(path/'summary.csv','x') as f:
            csv.writer(f,lineterminator='\n').writerows([header]+rows)
    with open(path/'summary.csv') as f:
        saved = list(csv.reader(f))
    assert saved[0] == header and len(saved) == len(rows)+1
    for row, actual in zip(rows,saved[1:]):
        assert actual[:4] == list(map(str,row[:4])) and int(actual[7]) == row[7]
        assert all(math.isclose(float(actual[k]), row[k], rel_tol=1e-10) for k in (4,5,6))
    score = {(r[0],r[1]):r[5] for r in rows}
    print('retain', all(score[b,'adaptive'] < min(score[b,'raw'],score[b,'global']) for b in DIGEST))
