import csv
import json
import sys
import time
from pathlib import Path

import torch
from design import DIGITS, PROMPTS, contexts, questions, solution

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.lm07.run import load
from experiments.lm08.run import Memory


@torch.inference_mode()
def run(folder, out):
    torch.set_num_threads(4)
    model, tok = load(folder)
    out.mkdir()
    def encode(s):
        return tok.encode(s, add_special_tokens=False)
    digits = [encode(str(i))[0] for i in DIGITS]
    assert all(encode(str(i)) == [digits[i]] for i in DIGITS)
    texts = list(contexts())
    scores, costs = [], []
    for prompt in PROMPTS:
        start = time.perf_counter()
        rows = [encode(prompt + t) for t in texts]
        assert all(r[-2:] == rows[0][-2:] for r in rows)
        assert all(encode(prompt + texts[0] + str(i)) == rows[0]+[digits[i]] for i in DIGITS)
        values = []
        for j in range(0, len(rows), 32):
            batch = [torch.tensor(r) for r in rows[j:j+32]]
            ids = torch.nn.utils.rnn.pad_sequence(batch, batch_first=True)
            h = model.model(ids, use_cache=False).last_hidden_state
            last = h[torch.arange(len(batch)), [len(r)-1 for r in batch]]
            values.extend(model.lm_head(last).log_softmax(1)[:, digits].tolist())
        scores.append(values)
        costs.append(dict(tokens=sum(map(len, rows)), seconds=time.perf_counter()-start))
        print(len(scores), costs[-1], flush=True)

    mem = Memory([], len(tok))
    history = ()
    start = time.perf_counter()
    with (out/'scores.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow('id branch digit raw pos neg one two q'.split())
        for i, (left, right, _, _) in enumerate(questions()):
            offset = 11*i
            first = scores[0][offset]
            keep = sorted(DIGITS, key=lambda x: -first[x])[:3]
            _, a, b = min((-(first[x]+scores[0][offset+1+x][y]), x, y)
                          for x in keep for y in DIGITS)
            for k in range(offset, offset+11):
                h = tuple(rows[k][-2:])
                for d in DIGITS:
                    writer.writerow([i, k-offset-1, d, *(s[k][d] for s in scores),
                                     mem.prob(h, digits[d])])
            for token in encode(solution(left, right, a, b)):
                mem.observe(history, token)
                history = (*history, token)[-2:]
    (out/'costs.json').write_text(json.dumps(dict(contexts=costs,
        memory_and_csv_seconds=time.perf_counter()-start, torch=torch.__version__), indent=2)+'\n')


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
