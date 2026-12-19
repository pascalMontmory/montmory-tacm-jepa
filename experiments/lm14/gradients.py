import csv
import json
from pathlib import Path
import torch
from torch.nn import functional as F
from measure import BOOKS,read_ids,forward


def test(model,tok,books,folder):
    with open(folder/'plan.json') as f:
        plan = json.load(f)
    variants = {'control':{(29,3):1,(29,4):1},'lm13':{(29,3):2,(29,4):4},
                'stack':{(int(i),h):2 for i,heads in plan.items() for h in heads}}
    model.requires_grad_(True)
    with open(folder/'gradients.csv','x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['book','mode','name','numel','ref_loss','loss','ref_norm','error_norm'])
        for book in BOOKS:
            _,seq = read_ids(Path(books)/(book+'.txt'),book,tok)
            tokens = torch.tensor(seq[1024:1537])
            def step(schedule):
                model.zero_grad(set_to_none=True)
                z = forward(model,tokens,schedule)
                loss = F.cross_entropy(model.lm_head(z[0]),tokens[385:])
                loss.backward()
                return loss.item()
            ref_loss = step({})
            ref = {k:p.grad.detach() for k,p in model.named_parameters()}
            for mode,schedule in variants.items():
                loss = step(schedule)
                for k,p in model.named_parameters():
                    g = ref[k]
                    writer.writerow([book,mode,k,g.numel(),ref_loss,loss,g.norm(dtype=torch.float64).item(),
                                     (p.grad-g).norm(dtype=torch.float64).item()])
                f.flush()
                print(book,mode,ref_loss,loss,flush=True)
            del ref,g
