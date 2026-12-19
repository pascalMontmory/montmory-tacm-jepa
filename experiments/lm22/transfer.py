"""Recompute tied gradients on new panels with coefficients fixed from LM-21."""
import csv
from pathlib import Path
import sys
import torch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lm21'))
from large import BOOKS,load,read_ids,panel


if __name__=='__main__':
    torch.set_num_threads(2)
    books,folder,out = sys.argv[1:]
    model,tok = load(Path(folder))
    seqs = [read_ids(Path(books)/(b+'.txt'),b,tok)[1] for b in BOOKS]
    with open(Path(out)/'transfer.csv','x') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['start','book','window','loss','raw','new','energy','cross',
                         'mean_sq','new_mean_sq','gap'])
        for start in (12288,20480):
            panel(model,seqs,start,writer)
            f.flush()
