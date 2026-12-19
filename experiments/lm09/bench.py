import csv
import random
import resource
import subprocess
import sys
from pathlib import Path
from time import perf_counter as clock

import torch
from head import objective

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm08.run import read_ids, load

CASES = [(128,'dense'), (128,'select'), (128,'block'), (512,'dense'), (512,'block')]


def setup(folder, book):
    torch.set_num_threads(4)
    torch.manual_seed(909)
    model, tok = load(Path(folder))
    model.requires_grad_(True).train()
    assert model.lm_head.bias is None and model.lm_head.weight is model.model.embed_tokens.weight
    _, seq = read_ids(Path(book), '1342', tok)
    return model, torch.tensor(seq[:3073]).unfold(0, 513, 512)


def backward(model, batch, active, mode):
    x, y = batch[:-1].unsqueeze(0), batch[1:].clone()
    y[:512-active] = -100
    h = model.model(x, use_cache=False).last_hidden_state
    loss = objective(h, model.lm_head.weight, y, mode)
    loss.backward()
    return loss.item()


def trial(folder, book, active, mode):
    model, batches = setup(folder, book)
    opt = torch.optim.SGD(model.parameters(), lr=.0001)
    writer = csv.writer(sys.stdout, lineterminator='\n')
    for i, batch in enumerate(batches):
        start = clock()
        opt.zero_grad(set_to_none=True)
        loss = backward(model, batch, active, mode)
        opt.step()
        elapsed = clock()-start
        writer.writerow([active, mode, i, loss, elapsed,
                         resource.getrusage(resource.RUSAGE_SELF).ru_maxrss])
        sys.stdout.flush()


if __name__ == '__main__':
    if len(sys.argv)==5:
        trial(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else:
        folder, book, output = sys.argv[1:]
        with open(output, 'x') as out:
            print('active,mode,step,loss,seconds,peak_kib',file=out,flush=True)
            order = random.Random(909).sample(CASES,len(CASES))
            if Path(output).name == 'reverse.csv':
                order.reverse()
            for active, mode in order:
                print(active, mode, flush=True)
                subprocess.run([sys.executable, __file__, folder, book, str(active), mode],
                               stdout=out, check=True)
