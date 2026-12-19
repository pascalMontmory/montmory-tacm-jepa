"""One causal sequence, SDPA for first 384 queries, explicit attention for last 128."""
import csv
import sys
from pathlib import Path
import torch
from torch.nn import functional as F

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from experiments.lm11.measure import load, BOOKS, read_ids, repeat_kv, rotate_half


def forward(model,seq,plan,writer=None,book=None):
    m = model.model
    x = m.embed_tokens(seq[None,:512])
    idx = torch.arange(512)
    cos,sin = (u[:,None] for u in m.rotary_emb(x,idx[None]))
    anchors = torch.cat((idx[:1],idx[353:]))
    for i,layer in enumerate(m.layers):
        a = layer.self_attn
        norm = layer.input_layernorm(x)
        def project(op,rotate=True):
            z = op(norm).view(1,512,-1,64).transpose(1,2)
            return z*cos+rotate_half(z)*sin if rotate else z
        q = project(a.q_proj)
        k = repeat_kv(project(a.k_proj),3)
        v = repeat_kv(project(a.v_proj,False),3)
        early = F.scaled_dot_product_attention(q[:,:,:384],k[:,:,:384],v[:,:,:384],is_causal=True)
        s = q[0,:,384:] @ k[0].mT / 8
        p = s.masked_fill(idx[None,:]>idx[384:,None],-torch.inf).softmax(-1)
        out = []
        for h in range(9):
            n = 2 if writer else plan.get((i,h))
            if n is not None:
                mass = p[h,:,1:353].sum(-1,keepdim=True)
                rep = s[h,::n,1:353].softmax(-1) @ v[0,h,1:353]
                z = p[h,:,anchors] @ v[0,h,anchors]+mass*rep.repeat_interleave(n,0)
            if writer or n is None:
                dense = p[h] @ v[0,h]
                if writer:
                    writer.writerow([book,i,h,dense.double().square().sum().item(),
                                     (z-dense).double().square().sum().item()])
                z = dense
            out.append(z)
        all_heads = torch.cat((early,torch.stack(out)[None]),2)
        r = x + a.o_proj(all_heads.transpose(1,2).reshape(1,512,576))
        x = r + layer.mlp(layer.post_attention_layernorm(r))
    return m.norm(x[:,384:])


def run(modeldir,books,folder,mode):
    torch.set_num_threads(4)
    model,tok = load(Path(modeldir))
    assert model.config.attention_dropout==0 and len(model.model.layers)==30
    folder = Path(folder)
    if mode=='map':
        folder.mkdir()
        with torch.inference_mode(),open(folder/'map.csv','x') as f:
            w = csv.writer(f,lineterminator='\n')
            w.writerow(['book','layer','head','energy','error'])
            for book in BOOKS:
                _,seq = read_ids(Path(books)/(book+'.txt'),book,tok)
                ids = torch.tensor(seq[:512])
                ours = forward(model,ids,{},w,book)
                ref = model.model(ids[None],use_cache=False).last_hidden_state[:,384:]
                print(book,'dense max', (ours-ref).abs().max().item(),flush=True)
                torch.testing.assert_close(ours,ref,rtol=1e-3,atol=1e-3)
    else:
        from gradients import test
        test(model,tok,books,folder)


if __name__ == '__main__':
    run(*sys.argv[1:])
