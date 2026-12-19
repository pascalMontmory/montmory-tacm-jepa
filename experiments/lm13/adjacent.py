"""Frozen AV schedule on four adjacent, non-overlapping windows."""
import csv
import sys
from pathlib import Path
import torch
from measure import BOOKS, load, read_ids, projections


@torch.inference_mode()
def run(modeldir,books,out):
    torch.set_num_threads(4)
    model,tok = load(Path(modeldir))
    with open(out,'x') as out_file:
        writer = csv.writer(out_file,lineterminator='\n')
        writer.writerow(['book','head','group','energy','error'])
        for book in BOOKS:
            _,seq = read_ids(Path(books)/(book+'.txt'),book,tok)
            q,k,v = projections(model,seq[512:1024])
            scores = q @ k.mT / 8
            scores.masked_fill_(torch.arange(512)[None,:]>torch.arange(384,512)[:,None],-torch.inf)
            p = scores.softmax(-1)
            anchors = torch.cat((torch.tensor([0]),torch.arange(353,512)))
            for h in range(9):
                n = {3:2,4:4}.get(h,1)
                if n==1:
                    approx = p[h] @ v[h]
                else:
                    weights = p[h,:,1:353]
                    mass = weights.sum(-1,keepdim=True)
                    rep = (weights[::n]/mass[::n]) @ v[h,1:353]
                    approx = p[h,:,anchors] @ v[h,anchors] + mass*rep.repeat_interleave(n,0)
                full = p[h] @ v[h]
                writer.writerow([book,h,n,full.square().sum().item(),(approx-full).square().sum().item()])


if __name__ == '__main__':
    run(*sys.argv[1:])
