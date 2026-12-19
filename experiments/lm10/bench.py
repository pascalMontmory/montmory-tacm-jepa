"""SmolLM2, Transformers 4.51.3. Single sequence, no padding, cache or dropout."""
import csv
import sys
from pathlib import Path
from time import perf_counter as clock

import torch
from torch.nn import functional as F
from transformers.models.llama.modeling_llama import rotate_half, repeat_kv

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm08.run import read_ids, load


def compact(layer, x, rotary, pos, drop=False):
    a = layer.self_attn
    cos, sin = (v[:, None] for v in rotary)
    norm = layer.input_layernorm(x)
    def heads(proj, states):
        return proj(states).view(1, states.size(1), -1, 64).transpose(1,2)
    q = heads(a.q_proj, norm[:,pos])
    k = heads(a.k_proj, norm)
    v = heads(a.v_proj, norm)
    q = q*cos[:,:,pos] + rotate_half(q)*sin[:,:,pos]
    k = k*cos + rotate_half(k)*sin
    keys = torch.arange(x.size(1), device=x.device)
    if drop:  # Negative control only.
        k,v,keys = k[:,:,pos],v[:,:,pos],keys[pos]
    visible = keys[None,:] <= pos[:,None]
    z = F.scaled_dot_product_attention(q, repeat_kv(k,3), repeat_kv(v,3),
                                       attn_mask=visible, scale=a.scaling)
    r = x[:,pos]+a.o_proj(z.transpose(1,2).reshape(1,len(pos),576))
    return r+layer.mlp(layer.post_attention_layernorm(r))


def trunk(m, ids, positions, rotary):
    x = m.embed_tokens(ids)
    for layer in m.layers[:-1]:
        x = layer(x, position_ids=positions, position_embeddings=rotary, use_cache=False)[0]
    return x


def bench(model, seq, out):
    m = model.model
    assert (len(m.layers), m.config.num_attention_heads, m.config.num_key_value_heads,
            m.config.hidden_size, m.config.intermediate_size) == (30,9,3,576,1536)
    assert m.config._attn_implementation=='sdpa' and m.config.attention_dropout==0
    assert model.lm_head.weight is m.embed_tokens.weight
    ids = seq[:512].unsqueeze(0)
    pos = torch.arange(384,512)
    positions = torch.arange(512).unsqueeze(0)
    with torch.no_grad():
        rotary = m.rotary_emb(m.embed_tokens(ids),positions)
        prefix = trunk(m,ids,positions,rotary)
        full = m(ids,use_cache=False).last_hidden_state
        ref = m.layers[-1](prefix,position_ids=positions,position_embeddings=rotary)[0]
        torch.testing.assert_close(m.norm(ref),full)
        irregular = torch.tensor([0,2,17,189,257,511])
        got = compact(m.layers[-1],prefix,rotary,irregular)
        torch.testing.assert_close(got,ref[:,irregular],atol=2e-5,rtol=1e-4)
        edited = ids.clone()
        edited[:,258:] = (edited[:,258:]+1)%m.config.vocab_size
        changed = compact(m.layers[-1],trunk(m,edited,positions,rotary),rotary,irregular)
        torch.testing.assert_close(got[:,:-1],changed[:,:-1],atol=2e-5,rtol=1e-4)
        print('irregular max', (got-ref[:,irregular]).abs().max().item(),
              'future max',(got[:,:-1]-changed[:,:-1]).abs().max().item(), flush=True)
    prefix.requires_grad_()

    def step(scope, mode):
        model.zero_grad(set_to_none=True)
        prefix.grad = None
        start = clock()
        x = trunk(m,ids,positions,rotary) if scope=='full' else prefix
        if mode=='select':
            z = m.layers[-1](x,position_ids=positions,position_embeddings=rotary)[0]
            kept = m.norm(z)[:,pos]
        else:
            kept = m.norm(compact(m.layers[-1],x,rotary,pos,drop=mode=='drop'))
        loss = (F.cross_entropy(model.lm_head(kept[0]),seq[pos+1]) if scope=='full'
                else kept.square().mean())
        loss.backward()
        return loss.item(), clock()-start

    with (out/'gradients.csv').open('x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['mode','name','numel','ref_loss','loss','ref_norm','error_norm'])
        loss0,_ = step('full','select')
        reference = {k:p.grad.detach() for k,p in model.named_parameters()}
        for mode in ('compact','drop'):
            loss,_ = step('full',mode)
            for k,p in model.named_parameters():
                a = reference[k]
                writer.writerow([mode,k,a.numel(),loss0,loss,a.norm(dtype=torch.float64).item(),
                                 (p.grad-a).norm(dtype=torch.float64).item()])
            print(mode,loss0,loss,flush=True)
        del reference,a
    with (out/'timing.csv').open('x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['scope','pair','mode','loss','seconds'])
        for scope in ('block','full'):
            modes = ['select','compact']
            for i in range(9):
                for mode in modes if i%2 else modes[::-1]:
                    writer.writerow([scope,i,mode,*step(scope,mode)])
                    f.flush()


if __name__ == '__main__':
    torch.set_num_threads(4)
    torch.manual_seed(909)
    model,tok = load(Path(sys.argv[1]))
    model.requires_grad_(True).train()
    _,ids = read_ids(Path(sys.argv[2]),'1342',tok)
    out = Path(sys.argv[3])
    out.mkdir()
    bench(model,torch.tensor(ids),out)
