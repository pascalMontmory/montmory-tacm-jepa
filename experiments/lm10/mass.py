"""Exploratory check of the discarded-mass bound, after the timing study."""
import csv
import sys
from pathlib import Path
import torch
from bench import load, read_ids, trunk, rotate_half, repeat_kv


@torch.inference_mode()
def measure(folder, book, out):
    torch.set_num_threads(4)
    model, tok = load(Path(folder))
    m = model.model
    _, seq = read_ids(Path(book),'1342',tok)
    ids = torch.tensor([seq[:512]])
    idx = torch.arange(512)
    rotary = m.rotary_emb(m.embed_tokens(ids),idx[None])
    layer = m.layers[-1]
    x = layer.input_layernorm(trunk(m,ids,idx[None],rotary))
    a = layer.self_attn
    cos, sin = (v[:,None] for v in rotary)
    def project(op):
        return op(x).view(1,512,-1,64).transpose(1,2)
    def rotate(z):
        return z*cos+rotate_half(z)*sin
    q = rotate(project(a.q_proj))[0,:,384:].double()
    k = repeat_kv(rotate(project(a.k_proj)),3)[0].double()
    v = repeat_kv(project(a.v_proj),3)[0].double()
    score = q @ k.transpose(1,2)/8
    score.masked_fill_(idx[None,:]>idx[384:,None], -torch.inf)
    p = score.softmax(-1)
    full = p @ v
    span = (v.cummax(1).values-v.cummin(1).values)[:,384:]
    with open(out,'x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['cut','head','position','deleted_mass','max_error','max_bound','min_slack'])
        for cut in (1,128,384):
            mass = p[:,:,:cut].sum(-1)
            kept = score[:,:,cut:].softmax(-1) @ v[:,cut:]
            error = (kept-full).abs()
            bound = mass[:,:,None]*span
            assert (error<=bound+1e-10).all()
            values = torch.stack((mass,error.amax(-1),bound.amax(-1),(bound-error).amin(-1)),2)
            for head, rows in enumerate(values.tolist()):
                for t, row in enumerate(rows,384):
                    writer.writerow([cut,head,t,*row])


if __name__ == '__main__':
    measure(*sys.argv[1:])
