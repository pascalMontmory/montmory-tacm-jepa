"""Score a disjoint tail using the first campaign's calibration only."""
import csv
import sys
from pathlib import Path

import torch
from run import load, Prior, text, DIGEST

OTHER = {'shakespeare':'alice', 'alice':'shakespeare', 'verne':'fantine', 'fantine':'verne'}


@torch.inference_mode()
def main(folder, paths, out):
    with open(out/'summary.csv') as f:
        weights = {(r['book'], r['mode']): float(r['weights']) for r in csv.DictReader(f)
                   if r['mode'] in ('global','mix')}
    model, tok = load(folder)
    priors, tests = {}, {}
    for book, path in zip(DIGEST, paths, strict=True):
        train, _, test = text(book, path)
        priors[book] = Prior(tok.encode(train, add_special_tokens=False, verbose=False), len(tok))
        tests[book] = tok.encode(test, add_special_tokens=False, verbose=False)
    with open(out/'tail.csv','x') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['book','start','offset','n','raw','global','mix','other','table'])
        for book, ids in tests.items():
            assert len(ids) >= 15*257
            b = weights[book,'mix']
            for start in range(len(ids)-5*257, len(ids), 257):
                seq = ids[start:start+257]
                key = torch.arange(256), torch.tensor(seq[1:])
                p = model(torch.tensor([seq[:-1]]), use_cache=False).logits[0].double().softmax(1)
                q, _ = priors[book].rows(seq[:-1])
                other, _ = priors[OTHER[book]].rows(seq[:-1])
                z = p*q.pow(weights[book,'global'])
                true = torch.stack([p[key], z[key]/z.sum(1), (1-b)*p[key]+b*q[key],
                                    (1-b)*p[key]+b*other[key], q[key]])
                for i, j in ((0,64),(64,256)):
                    writer.writerow([book,start,i,j-i,*(-true[:,i:j].log().sum(1)).tolist()])
            f.flush()


if __name__ == '__main__':
    torch.set_num_threads(4)
    main(Path(sys.argv[1]), sys.argv[2:6], Path(sys.argv[6]))
