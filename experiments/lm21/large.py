"""Actual tied embedding + output autograd, frozen checkpoint, two finite panels."""
import csv
import sys
from pathlib import Path
import torch
from torch.nn import functional as F
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.lm08.run import BOOKS,load,read_ids


def panel(model,seqs,start,writer):
    weight = model.lm_head.weight
    assert weight is model.model.embed_tokens.weight and model.lm_head.bias is None
    assert tuple(weight.shape)==(49152,576)
    weight.requires_grad_(True)
    with torch.no_grad():
        pilot = torch.tensor([s[start-512:start-448] for s in seqs])
        m = model.model(pilot,use_cache=False).last_hidden_state.mean((0,1))
    batch = torch.tensor([s[i:i+65] for s in seqs for i in range(start,start+256,64)])
    freq = torch.zeros(16,49152).scatter_add_(1,batch[:,1:],torch.full((16,64),1/64))
    centered = freq-freq.mean(0)
    assert centered.sum(0).abs().max()==0
    mean = torch.zeros_like(weight,dtype=torch.float64)
    shift = torch.zeros_like(mean)
    def sq(x):
        return x.norm(dtype=torch.float64).item()**2
    records = []
    for i,b in enumerate(batch):
        x = model.model(b[None,:64],use_cache=False).last_hidden_state[0]
        loss = F.cross_entropy(model.lm_head(x),b[1:])
        g, = torch.autograd.grad(loss,weight)
        z = torch.outer(centered[i],m)
        mean.add_(g,alpha=1/16)
        shift.add_(z,alpha=1/16)
        records.append([start,BOOKS[i//4],i%4,loss.item(),sq(g),sq(g+z),sq(z),
                        (g*z).sum(dtype=torch.float64).item()])
        del g,z,x,loss
    gap = shift.abs().max().item()
    assert gap<1e-7
    a,b = sq(mean),sq(mean+shift)
    for row in records:
        writer.writerow([*row,a,b,gap])
    print('panel',start,'mean shift',gap,flush=True)


if __name__=='__main__':
    torch.set_num_threads(4)
    books,folder,out = sys.argv[1:]
    model,tok = load(Path(folder))
    seqs = [read_ids(Path(books)/(b+'.txt'),b,tok)[1] for b in BOOKS]
    with open(Path(out)/'large.csv','x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['start','book','window','loss','raw','new','energy','cross',
                         'mean_sq','new_mean_sq','gap'])
        for start in (8192,16384):
            panel(model,seqs,start,writer)
            f.flush()
