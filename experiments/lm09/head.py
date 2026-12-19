"""First-order mean cross entropy for a bias-free linear output layer."""
import torch
from torch.nn import functional as F
from torch.autograd.function import once_differentiable


class BlockLoss(torch.autograd.Function):
    @staticmethod
    def forward(ctx, h, weight, y, chunk):
        dx = torch.empty_like(h)
        dw = torch.zeros_like(weight)
        total = h.new_zeros(())
        for i in range(0, len(y), chunk):
            x = h[i:i+chunk]
            target = y[i:i+chunk]
            rows = torch.arange(len(x), device=h.device)
            logp = F.linear(x, weight).log_softmax(1)
            total -= logp[rows, target].sum()
            delta = logp.exp_()
            delta[rows, target] -= 1
            delta.div_(len(y))
            torch.mm(delta, weight, out=dx[i:i+chunk])
            dw.addmm_(delta.T, x)
            del delta, logp
        ctx.save_for_backward(dx, dw)
        return total/len(y)

    @staticmethod
    @once_differentiable
    def backward(ctx, upstream):
        dx, dw = ctx.saved_tensors
        return dx*upstream, dw*upstream, None, None


def objective(hidden, weight, labels, mode, chunk=128):
    h = hidden.reshape(-1, hidden.shape[-1])
    y = labels.flatten()
    if mode == 'dense':
        return F.cross_entropy(F.linear(h, weight), y, ignore_index=-100)
    active = y != -100
    h, y = h[active], y[active]
    if not len(y):
        raise ValueError('mean loss requires a supervised target')
    if mode == 'select':
        return F.cross_entropy(F.linear(h, weight), y)
    if mode != 'block' or chunk < 1:
        raise ValueError('invalid mode or block size')
    if y.min() < 0 or y.max() >= len(weight):
        raise ValueError('target outside vocabulary')
    return BlockLoss.apply(h, weight, y, chunk)
