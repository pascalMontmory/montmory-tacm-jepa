"""Exploratory control. Keep the optimizer and fit the same one-hot target as SVD."""
import run
from pathlib import Path
import csv
import sys
import torch


def squared(scores, target):
    return (scores - torch.eye(5)[target]).square().mean()


if __name__ == '__main__':
    sets = run.data()
    labels = {s: run.label(s) for s in sets['train']}
    with Path(sys.argv[1]).open('x') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['seed', *sets])
        for seed in range(5):
            model = run.fit('bilinear', seed, labels, squared)
            writer.writerow([seed, *(int((model(*run.pack(words)).argmax(1) ==
                torch.tensor(list(map(run.label, words)))).sum()) for words in sets.values())])
