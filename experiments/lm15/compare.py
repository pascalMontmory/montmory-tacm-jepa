import csv
import json
import torch
from torch.nn import functional as F
from measure import step,energy


def reduced(layer,removed):
    keep = torch.tensor(sorted(set(range(1536))-set(removed)))
    assert len(keep)==1440
    def compact(x):
        gate = F.linear(x,layer.gate_proj.weight.index_select(0,keep))
        up = F.linear(x,layer.up_proj.weight.index_select(0,keep))
        return F.linear(F.silu(gate)*up,layer.down_proj.weight.index_select(1,keep))
    return compact


def test(model,seqs,out):
    plan = json.loads((out/'plan.json').read_text())
    with open(out/'gradients.csv','x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['book','mode','name','size','dense_loss','loss','dense_sq','error_sq'])
        for book,tokens in seqs.items():
            baseline = step(model,tokens)
            ref = {k:p.grad.detach() for k,p in model.named_parameters()}
            norms = {k:energy(g) for k,g in ref.items()}
            for mode in ('matrices','layers','moment','norm'):
                freeze = mode in ('matrices','layers')
                if freeze:
                    for k,p in model.named_parameters():
                        p.requires_grad_(k not in plan[mode])
                else:
                    for i,layer in enumerate(model.model.layers):
                        layer.mlp.forward = reduced(layer.mlp,plan[mode][i])
                loss = step(model,tokens)
                total = 0
                for k,p in model.named_parameters():
                    if freeze and k in plan[mode]:
                        assert p.grad is None
                        gap = norms[k]
                    else:
                        gap = energy(p.grad-ref[k])
                    writer.writerow([book,mode,k,p.numel(),baseline,loss,norms[k],gap])
                    total += gap
                f.flush()
                print(book,mode,loss-baseline,(total/sum(norms.values()))**.5,flush=True)
                if freeze:
                    model.requires_grad_(True)
                else:
                    for layer in model.model.layers:
                        del layer.mlp.forward
            del ref
