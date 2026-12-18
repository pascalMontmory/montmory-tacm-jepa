"""Descriptive post-protocol selection extension."""
from run import torch, ExitStack, csv, ROOT, SEEDS, train

if __name__=='__main__':
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    with ExitStack() as stack:
        writers={}
        for name in ['steps','decisions','banks','runs','margins']:
            writers[name]=csv.writer(stack.enter_context((ROOT/('extra_'+name+'.csv')).open('w')),lineterminator='\n')
            if name=='margins':
                cols=['seed','policy','wave','time']+['m'+str(i) for i in range(256)]
            else:
                with (ROOT/(name+'.csv')).open() as f:
                    cols=next(csv.reader(f))
            writers[name].writerow(cols)
        for i,seed in enumerate(SEEDS):
            for policy in (['memory','even'] if i%2 else ['even','memory']):
                train(seed,'persistent',policy,writers)
