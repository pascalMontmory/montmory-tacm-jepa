"""Exploratory matched smoothing plus independent sequential spot checks."""
from measure import DIGEST,book,fit,probabilities,baselines,losses,np
import csv
from pathlib import Path
import sys


def scalar(model,prefix,uni):
    h,a,w = model
    for b in prefix:
        h = h @ a[b]
        h = h/(np.linalg.norm(h) or 1)
    scores = np.maximum(0,h @ w)
    return scores/scores.sum() if scores.sum() else uni


def audit(data):
    cut,end = 8*len(data)//10,9*len(data)//10
    train,segment = data[:cut],data[end-8:]
    uni = (np.bincount(train,minlength=256)+1/256)/(len(train)+1)
    base = baselines(train,segment,uni)
    model = fit(train,64)
    counts = np.zeros((256,256),dtype=np.int64)
    np.add.at(counts,(train[:-2],train[1:-1]),1)
    n = counts[segment[6:-2],segment[7:-1]]
    for depth,p,_,_ in probabilities(model,segment,uni,(2,4,8)):
        for i in np.linspace(0,len(p)-1,37,dtype=int):
            at = i+8
            predicted = scalar(model,segment[at-depth:at],uni)
            np.testing.assert_allclose(p[i],predicted[segment[at]],atol=1e-10,rtol=1e-8)
        if depth==2:
            score = losses((n*p+10*base['bi'])/(n+10)).mean()
    return len(n),score,losses(base['tri']).mean()


if __name__ == '__main__':
    with Path(sys.argv[2]).open('x') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(['book','bytes','matched','tri'])
        for name in DIGEST:
            writer.writerow([name,*audit(book(Path(sys.argv[1])/name))])
