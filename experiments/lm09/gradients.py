"""Full-model audit at fixed weights, outside the timing processes."""
import csv
import sys
import torch
from bench import CASES, setup, backward


def compare(model, batch, active, writer):
    model.zero_grad(set_to_none=True)
    ref_loss = backward(model, batch, active, 'dense')
    ref = {k:p.grad.detach() for k,p in model.named_parameters()}
    assert sum(x.numel() for x in ref.values()) == model.num_parameters()
    for size, mode in CASES:
        if size!=active or mode=='dense':
            continue
        model.zero_grad(set_to_none=True)
        loss = backward(model, batch, size, mode)
        for k,p in model.named_parameters():
            a = ref[k]
            assert p.grad is not None
            delta = p.grad-a
            writer.writerow([size, mode, ref_loss, loss, k, a.numel(),
                             a.norm(dtype=torch.float64).item(),
                             delta.norm(dtype=torch.float64).item(),
                             delta.abs().max().item()])
            del delta


if __name__ == '__main__':
    model, batches = setup(*sys.argv[1:3])
    with open(sys.argv[3],'x') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(['active','mode','ref_loss','loss','name','numel',
                         'ref_norm','error_norm','max_error'])
        for size in (128,512):
            compare(model,batches[0],size,writer)
            out.flush()
