"""Offline screening audit. Dense scores are diagnostics and oracle inputs only."""
import csv
import sys
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm08.run import BOOKS, load, read_ids
from experiments.lm10.bench import trunk, repeat_kv, rotate_half


def projections(model, seq):
    m = model.model
    ids = torch.tensor([seq[:512]])
    idx = torch.arange(512)[None]
    rotary = m.rotary_emb(m.embed_tokens(ids),idx)
    last = m.layers[-1]
    x = last.input_layernorm(trunk(m,ids,idx,rotary))
    att = last.self_attn
    cos,sin = (u[:,None] for u in rotary)
    def project(op, rotate=True):
        z = op(x).view(1,512,-1,64).transpose(1,2)
        return (z*cos+rotate_half(z)*sin if rotate else z).double()
    return (project(att.q_proj)[0,:,384:], repeat_kv(project(att.k_proj),3)[0],
            repeat_kv(project(att.v_proj,False),3)[0])


def pick(weights, budget):
    ordered, indices = weights.sort(-1)
    take = ordered.cumsum(-1) <= budget
    return torch.zeros_like(take).scatter_(-1, indices, take)


def audit(writer, book, q, k, v, size):
    t = torch.arange(384,512)
    anchors = torch.cat((torch.tensor([0]),torch.arange(353,512)))
    anchor_scores = q @ k[:,anchors].mT / 8
    anchor_scores.masked_fill_(anchors[None,:]>t[:,None], -torch.inf)
    z = anchor_scores.exp().sum(-1,keepdim=True)
    blocks = k[:,1:353].reshape(9,-1,size,64)
    cap = (q.clamp_min(0) @ blocks.amax(2).mT + q.clamp_max(0) @ blocks.amin(2).mT)/8
    upper = size*cap.exp()
    # Gate chosen before forming any of the candidate scores.
    gates = {eps:pick(upper,z*eps/(1-eps)) for eps in (.01,.05)}
    scores = q @ k.mT / 8
    scores.masked_fill_(torch.arange(512)[None,:]>t[:,None], -torch.inf)
    w = scores.exp()
    total = w.sum(-1,keepdim=True)
    exact = w[:,:,1:353].reshape(9,128,-1,size).sum(-1)
    assert (exact <= upper*(1+1e-10)).all()
    full = (w/total) @ v
    span = (v.cummax(1).values-v.cummin(1).values)[:,384:]
    for eps, gate in gates.items():
        anchor = pick(exact,z*eps/(1-eps))
        oracle = pick(exact,total*eps)
        kept = w.clone()
        kept[:,:,1:353].masked_fill_(gate.repeat_interleave(size,-1),0)
        mass = (exact*gate).sum(-1,keepdim=True)/total
        diff = ((kept/kept.sum(-1,keepdim=True)) @ v-full).abs()
        slack = (mass*span-diff).amin(-1)
        assert mass.max() <= eps+1e-10 and slack.min() >= -1e-10
        counts = [mask.sum(-1)*size for mask in (gate,anchor,oracle)]
        for h in range(9):
            writer.writerow([book,size,eps,h,int((t+1).sum()),2*128*(352//size),
                             *(int(c[h].sum()) for c in counts),mass[h].max().item(),
                             diff[h].max().item(),slack[h].min().item()])


@torch.inference_mode()
def run(modeldir, books, out):
    torch.set_num_threads(4)
    model,tok = load(Path(modeldir))
    with open(out,'x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['book','size','eps','head','visible','cost','screen','anchor','oracle',
                         'max_mass','max_error','min_slack'])
        for book in BOOKS:
            _,seq = read_ids(Path(books)/(book+'.txt'),book,tok)
            q,k,v = projections(model,seq)
            for size in (16,32):
                audit(writer,book,q,k,v,size)
            print(book,flush=True)


if __name__ == '__main__':
    run(*sys.argv[1:])
