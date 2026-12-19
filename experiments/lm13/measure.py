"""Causal sharing of unnormalized prefix sums, with dense diagnostic controls."""
import csv
import sys
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm11.measure import BOOKS, load, read_ids, projections


def close(x,y):
    torch.testing.assert_close(x,y,atol=1e-10,rtol=1e-10)


def prefix(q,k,v,step):
    w = (q[:,::step] @ k[:,1:353].mT / 8).exp()
    return w.sum(-1,keepdim=True),w @ v[:,1:353]


def audit(writer,book,q,k,v):
    anchors = torch.cat((torch.tensor([0]),torch.arange(353,512)))
    future = torch.arange(384,512)[:,None] < anchors[None,:]
    u = q @ k[:,anchors].mT / 8
    u.masked_fill_(future,-torch.inf)
    z = u.exp().sum(-1,keepdim=True)
    b = u.exp() @ v[:,anchors]
    h = b/z
    # Compute the causal variants before the dense reference.
    variants = {n:prefix(q,k,v,n) for n in (2,4,8,1)}
    scores = q @ k.mT / 8
    scores.masked_fill_(torch.arange(512)[None,:]>torch.arange(384,512)[:,None],-torch.inf)
    full = scores.softmax(-1) @ v
    w,y = variants[1]
    a,f = w/(z+w),y/w
    close(full,a*f+(1-a)*h)
    for n,(weight,value) in variants.items():
        w0 = weight.repeat_interleave(n,1)
        y0 = value.repeat_interleave(n,1)
        causal = (b+y0)/(z+w0)
        close(causal[:,::n],full[:,::n])
        d,c = w0/(z+w0),y0/w0
        close(full-causal,a*(f-c)+(a-d)*(c-h))
        fixed = a*(f-c)
        # Least-squares representative per head, group and value coordinate.
        def grouped(x):
            return x.reshape(9,128//n,n,-1)
        weighted = grouped(a.square())
        center = (weighted*grouped(f)).sum(2)/weighted.sum(2)
        avg = center.repeat_interleave(n,1)
        optimal = a*(f-avg)
        excess = a*(avg-c)
        close(grouped(fixed.square()).sum(2),
              grouped(optimal.square()+excess.square()).sum(2))
        sums = [x.square().sum((1,2)) for x in (full,full-causal,fixed,optimal,excess)]
        for head,row in enumerate(torch.stack(sums,1).tolist()):
            writer.writerow([book,n,head,*row,(a-d)[head].abs().max().item()])


@torch.inference_mode()
def run(modeldir,books,out):
    torch.set_num_threads(4)
    model,tok = load(Path(modeldir))
    with open(out,'x') as out_file:
        writer = csv.writer(out_file,lineterminator='\n')
        writer.writerow(['book','group','head','energy','causal','fixed','optimal','excess','mass_gap'])
        for book in BOOKS:
            _,seq = read_ids(Path(books)/(book+'.txt'),book,tok)
            audit(writer,book,*projections(model,seq))
            print(book,flush=True)


if __name__ == '__main__':
    run(*sys.argv[1:])
