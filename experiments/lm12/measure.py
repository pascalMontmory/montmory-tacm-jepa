"""Partial scores and Cauchy-Schwarz residuals. Full scores for audit only."""
import csv
import sys
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm11.measure import BOOKS, load, read_ids, projections, pick


def bounds(q, keys):
    # Each KV group is shared by three heads.
    assert torch.equal(keys, keys[::3].repeat_interleave(3,0))
    k = keys[::3]
    mean = k.mean(1,keepdim=True)
    x = k-mean
    offset = q @ mean.repeat_interleave(3,0).mT
    _,_,vt = torch.linalg.svd(x,full_matrices=False)
    for method in ('channels','pca'):
        for r in (8,16,32,48):
            if method=='pca':
                basis = vt[:,:r].mT
                qp = q @ basis.repeat_interleave(3,0)
                kp = x @ basis
            else:
                qp,kp = q[:,:,:r],x[:,:,:r]
            def remainder(y,part):
                return (y.square().sum(-1)-part.square().sum(-1)).clamp_min(0).sqrt()
            uq = remainder(q,qp)
            uk = remainder(x,kp).repeat_interleave(3,0)
            base = offset + qp @ kp.repeat_interleave(3,0).mT
            yield method,r,(base+uq[:,:,None]*uk[:,None,:])/8


def audit(writer,book,q,k,v):
    t = torch.arange(384,512)
    anchors = torch.cat((torch.tensor([0]),torch.arange(353,512)))
    a = q @ k[:,anchors].mT / 8
    a.masked_fill_(anchors[None,:]>t[:,None], -torch.inf)
    z = a.exp().sum(-1,keepdim=True)
    decisions = []
    for method,r,cap in bounds(q,k[:,1:353]):
        upper = cap.exp().reshape(9,128,22,16).sum(-1)
        for eps in (.01,.05):
            decisions.append((method,r,eps,cap,pick(upper,z*eps/(1-eps))))
    # All decisions have been made before the candidate dot products.
    scores = q @ k.mT / 8
    scores.masked_fill_(torch.arange(512)[None,:]>t[:,None], -torch.inf)
    p = scores.softmax(-1)
    full = p @ v
    span = (v.cummax(1).values-v.cummin(1).values)[:,384:]
    for method,r,eps,cap,gate in decisions:
        margin = cap-scores[:,:,1:353]
        assert margin.min() >= -1e-10
        drop = gate.repeat_interleave(16,-1)
        mass = (p[:,:,1:353]*drop).sum(-1,keepdim=True)
        kept = scores.clone()
        kept[:,:,1:353].masked_fill_(drop,-torch.inf)
        diff = (kept.softmax(-1) @ v-full).abs()
        slack = mass*span-diff
        assert mass.max() <= eps+1e-10 and slack.min() >= -1e-10
        for h in range(9):
            writer.writerow([book,h,method,r,eps,drop[h].sum().item(),margin[h].min().item(),
                             margin[h].mean().item(),mass[h].max().item(),slack[h].min().item(),
                             (diff[h].norm()/full[h].norm()).item()])


@torch.inference_mode()
def run(modeldir,books,out):
    torch.set_num_threads(4)
    model,tok = load(Path(modeldir))
    with open(out,'x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['book','head','method','rank','eps','removed','min_margin',
                         'mean_margin','max_mass','min_slack','relative_l2'])
        for book in BOOKS:
            _,seq = read_ids(Path(books)/(book+'.txt'),book,tok)
            audit(writer,book,*projections(model,seq))
            print(book,flush=True)


if __name__ == '__main__':
    run(*sys.argv[1:])
