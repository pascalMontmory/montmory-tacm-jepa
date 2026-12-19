"""Post hoc nonempty control for the coordinate-wise audit."""
import csv
import sys
from pathlib import Path
import torch
from measure import BOOKS, load, read_ids, projections, pick


@torch.inference_mode()
def run(modeldir, books, out):
    torch.set_num_threads(4)
    model,tok = load(Path(modeldir))
    with open(out,'x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['book','head','oracle','max_mass','max_error','min_slack','relative_l2'])
        for book in BOOKS:
            _,seq = read_ids(Path(books)/(book+'.txt'),book,tok)
            q,k,v = projections(model,seq)
            scores = q @ k.mT / 8
            scores.masked_fill_(torch.arange(512)[None,:]>torch.arange(384,512)[:,None], -torch.inf)
            p = scores.softmax(-1)
            blocks = p[:,:,1:353].reshape(9,128,22,16).sum(-1)
            drop = pick(blocks,0.01)
            mass = (drop*blocks).sum(-1,keepdim=True)
            scores[:,:,1:353].masked_fill_(drop.repeat_interleave(16,-1),-torch.inf)
            full = p @ v
            diff = (scores.softmax(-1) @ v-full).abs()
            span = (v.cummax(1).values-v.cummin(1).values)[:,384:]
            slack = mass*span-diff
            assert mass.max() <= .01+1e-10 and slack.min() >= -1e-10
            for h in range(9):
                writer.writerow([book,h,16*drop[h].sum().item(),mass[h].max().item(),
                                 diff[h].max().item(),slack[h].min().item(),
                                 (diff[h].norm()/full[h].norm()).item()])


if __name__ == '__main__':
    run(*sys.argv[1:])
