import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm02.run import SHA
from experiments.lm06.run import BOOKS

DIGEST = dict(shakespeare=SHA['en'], fantine=SHA['fr'], alice=BOOKS['en'], verne=BOOKS['fr'])
GRID = (0., .025, .05, .1, .2, .4)
SCALE = (1., .9, 1.1, .8, 1.2)
FAMILIES = {'product': GRID, 'mix': GRID, 'scale': SCALE}


def text(book, path):
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DIGEST[book]
    s = raw.decode().replace('\r\n', '\n')
    if book != 'shakespeare':
        s = s.split('*** START OF')[1].split('\n', 1)[1].split('*** END OF')[0]
    a, b = 8*len(s)//10, 9*len(s)//10
    return s[:a], s[a:b], s[b:]


class Prior:
    def __init__(self, ids, v):
        self.base = (torch.bincount(torch.tensor(ids), minlength=v).double()+1/v)/(len(ids)+1)
        self.count = defaultdict(Counter)
        for i in range(1, len(ids)):
            self.count[ids[i-1]][ids[i]] += 1
            if i > 1:
                self.count[ids[i-2], ids[i-1]][ids[i]] += 1

    def rows(self, prefix):
        q = self.base.repeat(len(prefix), 1)
        support = torch.zeros(len(prefix), dtype=torch.long)
        for i, t in enumerate(prefix):
            keys = [t] if i == 0 else [t, (prefix[i-1], t)]
            for key in keys:
                counts = self.count.get(key)
                if counts:
                    total = sum(counts.values())
                    q[i].mul_(10)
                    q[i, list(counts)] += torch.tensor(list(counts.values()), dtype=q.dtype)
                    q[i].div_(10+total)
                    if isinstance(key, tuple):
                        support[i] = total
        return q, support


def losses(scores, target, q, support):
    rows = torch.arange(len(target))
    logp = scores.log_softmax(1)
    entropy = -(logp.exp()*logp).sum(1)
    code = 3*torch.bucketize(support, torch.tensor([1, 10]), right=True)
    code += torch.bucketize(entropy, torch.tensor([2., 4.]), right=True)
    raw = -logp[rows, target]
    logq = q.log().to(scores.dtype)
    result = {}
    for family, grid in FAMILIES.items():
        values = [raw.double()]
        for b in grid[1:]:
            if family == 'mix':
                ce = -((1-b)*(-raw.double()).exp()+b*q[rows, target]).log()
            else:
                z = scores + b*logq if family == 'product' else scores*b
                ce = -z.log_softmax(1)[rows, target]
            values.append(ce.double())
        result[family] = torch.stack(values, 1)
    return code, result


def load(folder):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    for line in Path(__file__).with_name('model.sha256').read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest() == digest
    tok = AutoTokenizer.from_pretrained(folder, local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True,
                torch_dtype=torch.float32, use_safetensors=True, trust_remote_code=False)
    model.eval().requires_grad_(False)
    assert model.num_parameters() == 134515008 and len(tok) == model.config.vocab_size
    assert not any(p.requires_grad for p in model.parameters())
    return model, tok


@torch.inference_mode()
def measure(folder, paths, output):
    model, tok = load(folder)
    output.mkdir()
    with (output/'grid.csv').open('w') as f, (output/'books.csv').open('w') as info:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['book','split','block','group','n','family','value','loss_sum'])
        meta = csv.writer(info, lineterminator='\n')
        meta.writerow(['book','prefix','cal','test','prior_s','model_s','grid_s'])
        for book, path in zip(DIGEST, paths, strict=True):
            train, cal, test = [tok.encode(s, add_special_tokens=False, verbose=False)
                                for s in text(book, path)]
            start = perf_counter()
            prior = Prior(train, len(tok))
            setup = perf_counter()-start
            forward = grid = 0.
            for split, ids in [('cal', cal), ('test', test)]:
                for block in range(min(10, len(ids)//257)):
                    seq = ids[block*257:(block+1)*257]
                    start = perf_counter()
                    scores = model(torch.tensor([seq[:-1]]), use_cache=False).logits[0]
                    forward += perf_counter()-start
                    start = perf_counter()
                    q, support = prior.rows(seq[:-1])
                    code, tables = losses(scores, torch.tensor(seq[1:]), q, support)
                    for family, values in tables.items():
                        for group in range(9):
                            part = values[code == group]
                            for b, total in zip(FAMILIES[family], part.sum(0).tolist()):
                                writer.writerow([book, split, block, group, len(part), family, b, total])
                    grid += perf_counter()-start
                f.flush()
                print(book, split, len(ids), flush=True)
            meta.writerow([book, len(train), len(cal), len(test), setup, forward, grid])
            info.flush()


if __name__ == '__main__':
    torch.set_num_threads(4)
    measure(Path(sys.argv[1]), sys.argv[2:6], Path(sys.argv[6]))
