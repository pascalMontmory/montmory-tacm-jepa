import csv
import hashlib
import sys
from pathlib import Path

import duckdb
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from experiments.lm08.run import Memory, Policy, load

SHA = '2ab7fa78cff338d2ce452d61ab48727becc0a6b15e044f7b1078b57ca69cfba3'


@torch.inference_mode()
def compare(folder, corpus, out):
    torch.set_num_threads(4)
    assert hashlib.sha256(corpus.read_bytes()).hexdigest() == SHA
    rows = duckdb.read_parquet(str(corpus)).order('cast(id as integer)').fetchall()
    assert len(rows)==127085 and all(i==int(r[0]) for i,r in enumerate(rows))
    model, tok = load(folder)
    def encode(start, stop, lang):
        s = ' '.join(r[1][lang] for r in rows[start:stop])
        return tok.encode(s, add_special_tokens=False, verbose=False)
    with out.open('x') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['start','lines','lang','prefix_tokens','chars','tokens','raw_nats',
                         'mixed_nats','last_weight','mean_weight'])
        for start in range(4000,124000,10000):
            lines = 40
            while lines > 0:
                ends = {l: encode(start,start+lines,l) for l in ('en','fr')}
                if max(map(len,ends.values()))<=2048:
                    break
                lines -= 1
            assert lines>0
            for lang, seq in ends.items():
                prefix = encode(start-1024, start, lang)
                mem = Memory(prefix+[seq[0]], len(tok))
                h = (prefix[-1],seq[0])
                policy = Policy()
                hidden = model.model(torch.tensor([seq[:-1]]),use_cache=False).last_hidden_state[0]
                logp = []
                for i in range(0,len(hidden),256):
                    scores = model.lm_head(hidden[i:i+256])
                    logp.extend(scores.log_softmax(1)[torch.arange(len(scores)),
                                torch.tensor(seq[1+i:1+i+len(scores)])].double().tolist())
                import math
                total, mass = 0., 0.
                for y, lp in zip(seq[1:], logp, strict=True):
                    w = policy.predict()
                    p, q = math.exp(lp), mem.prob(h,y)
                    total -= math.log((1-w)*p+w*q)
                    mass += w
                    policy.observe(p,q)
                    mem.observe(h,y)
                    h = (h[1],y)
                chars = len(tok.decode(seq[1:],clean_up_tokenization_spaces=False))
                writer.writerow([start,lines,lang,len(prefix),chars,len(logp),-sum(logp),
                                 total,w,mass/len(logp)])
                f.flush()
            print(start,lines,flush=True)


if __name__ == '__main__':
    compare(*map(Path,sys.argv[1:]))
