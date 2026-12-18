"""Exploratory paired schedule control following initial AB-21 results."""
import csv
import tempfile
from pathlib import Path
import numpy as np
from scipy.stats import t
from run import ROOT, train, torch


class Capture:
    def __init__(self):
        self.data=[]

    def writerows(self,rows):
        self.data.extend(rows)

    def writerow(self,row):
        self.data.append(row)


torch.set_num_threads(1)
torch.use_deterministic_algorithms(True)
scores=[]
with tempfile.TemporaryDirectory() as tmp, (ROOT/'schedule_steps.csv').open('w') as f, (ROOT/'schedule_banks.csv').open('w') as b:
    steps=csv.writer(f,lineterminator='\n')
    banks=csv.writer(b,lineterminator='\n')
    steps.writerow('seed method step n loss mse sig aux grad mask kish'.split())
    banks.writerow('seed method role state label'.split())
    for seed in range(211000,211012):
        values=[]
        for uniform in (False,True):
            writers={k:Capture() for k in ('runs','banks','steps')}
            train(seed,'active64',writers,uniform=uniform,destination=Path(tmp))
            file=f'{seed}_active64.npz'
            values.append(writers['runs'].data[0][2])
            if not uniform:
                active=writers['banks'].data
                with np.load(ROOT/file) as ref,np.load(Path(tmp)/file) as other:
                    for k in ref.files:
                        np.testing.assert_array_equal(other[k],ref[k])
            else:
                assert writers['banks'].data[:16]==active[:16]
                for key,sink in [('banks',banks),('steps',steps)]:
                    for row in writers[key].data:
                        row[1]='uniform64'
                        sink.writerow(row)
                (ROOT/f'{seed}_uniform64.npz').write_bytes((Path(tmp)/file).read_bytes())
        scores.append([seed,*values,values[0]-values[1]])
with (ROOT/'schedule.csv').open('w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['seed','active','uniform','difference'])
    out.writerows(scores)
d=np.array(scores)[:,-1]
w=t.ppf(.975,11)*d.std(ddof=1)/np.sqrt(12)
print('means active, uniform, difference',np.mean(scores,axis=0)[1:])
print('95% descriptive interval',d.mean()-w,d.mean()+w,'wins',sum(d>0))
