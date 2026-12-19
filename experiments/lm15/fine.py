"""Dense gradient audit only. Each item joins three disjoint parameter slices."""
import sys
from pathlib import Path
import numpy as np
from measure import BOOKS,step,energy,load,read_ids,torch


def run(modeldir,books,out):
    torch.set_num_threads(4)
    model,tok = load(Path(modeldir))
    model.requires_grad_(True)
    raw = []
    for start in (1536,3584):
        for book in BOOKS:
            _,seq = read_ids(Path(books)/(book+'.txt'),book,tok)
            tokens = torch.tensor(seq[start:start+513])
            loss = step(model,tokens)
            total = sum(energy(p.grad) for p in model.parameters())
            channels = []
            for layer in model.model.layers:
                m = layer.mlp
                channels.append(sum(op.weight.grad.double().square().sum(dim) for op,dim in
                                    [(m.gate_proj,1),(m.up_proj,1),(m.down_proj,0)]))
            raw.append(torch.cat([torch.tensor([total],dtype=torch.float64),*channels]).numpy())
            print(start,book,loss,flush=True)
    with (Path(out)/'fine.npy').open('xb') as f:
        np.save(f,np.array(raw),allow_pickle=False)


if __name__=='__main__':
    run(*sys.argv[1:])
