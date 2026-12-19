"""Static MLP channel removal and selective weight differentiation."""
import csv
import json
import sys
from pathlib import Path
import torch
from torch.nn import functional as F

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.lm08.run import BOOKS, load, read_ids


def step(model,tokens):
    model.zero_grad(set_to_none=True)
    x = model.model(tokens[None,:512],use_cache=False).last_hidden_state[0,384:]
    loss = F.cross_entropy(model.lm_head(x),tokens[385:])
    loss.backward()
    return loss.item()


def energy(x):
    return x.detach().norm(dtype=torch.float64).item()**2


def calibrate(model,seqs,out):
    out.mkdir()
    second = torch.zeros(30,1536,dtype=torch.float64)
    def hook(i):
        def record(module,args):
            z = args[0].detach().double()[0]
            assert z.shape==(512,1536)
            second[i].add_(z.square().mean(0)/4)
        return record
    handles = [layer.mlp.down_proj.register_forward_pre_hook(hook(i))
               for i,layer in enumerate(model.model.layers)]
    with open(out/'calibration.csv','x') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['book','name','size','energy'])
        for book,tokens in seqs.items():
            print(book,step(model,tokens),flush=True)
            for name,p in model.named_parameters():
                w.writerow([book,name,p.numel(),energy(p.grad)])
    for handle in handles:
        handle.remove()
    with open(out/'channels.csv','x') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['layer','channel','second','column_sq'])
        for i,layer in enumerate(model.model.layers):
            col = layer.mlp.down_proj.weight.detach().double().square().sum(0)
            for j in range(1536):
                w.writerow([i,j,second[i,j].item(),col[j].item()])
    from schedule import select
    with open(out/'plan.json','x') as f:
        json.dump(select(out),f)
        f.write('\n')


def run(modeldir,books,out,mode):
    torch.set_num_threads(4)
    model,tok = load(Path(modeldir))
    model.requires_grad_(True)
    assert model.config.attention_dropout==0 and sum(p.numel() for p in model.parameters())==134515008
    start = {'calibrate':1536,'test':2560}[mode]
    seqs = {}
    for book in BOOKS:
        _,seq = read_ids(Path(books)/(book+'.txt'),book,tok)
        seqs[book] = torch.tensor(seq[start:start+513])
    if mode=='calibrate':
        calibrate(model,seqs,Path(out))
    else:
        from compare import test
        test(model,seqs,Path(out))


if __name__=='__main__':
    run(*sys.argv[1:])
