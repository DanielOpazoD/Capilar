"""Evaluar el reloj adicional solo sobre el soporte físico exigido por ambos lectores."""
import sys
import json
import numpy as np
import torch

from banco37 import ROOT
from base37 import paired
from inferir37 import batch, initial_frame, stability
from politica36 import load, decision


def eligible(q):
    return not q.get('reason') and .60*q['signal']+.40*q['witness'] > load()['floor'] and (
        q['signal'] > 3. and q['witness'] > 1.5)


def compute(bank):
    dest = ROOT/(bank+'-senales.jsonl')
    def flush(group, f):
        valid = [x for r,q,x in group if eligible(q)]
        it = iter(batch(np.stack(valid)) if valid else [])
        for r,q,_ in group:
            z = next(it) if eligible(q) else {}
            print(json.dumps(dict(row=r,q=q,z=z), allow_nan=False), file=f)
        group.clear()
    current, ref = None, None
    group = []
    with dest.with_suffix('.part').open('w') as f:
        for r,q,x in paired(bank):
            if eligible(q):
                if current != r['key']:
                    current = r['key']
                    ref = initial_frame(ROOT/bank/'clips'/(current+'.mp4'))
                q.update(stability(x,r,ref))
            group.append((r,q,x))
            if len(group) >= 192:
                flush(group,f)
        flush(group,f)
    dest.with_suffix('.part').replace(dest)
    print(bank, 'señales listas', flush=True)


def read(bank):
    for line in (ROOT/(bank+'-senales.jsonl')).read_text().splitlines():
        v = json.loads(line)
        yield v['row'], v['q'], v['z']


if __name__ == '__main__':
    torch.set_num_threads(2)
    for name in sys.argv[1:]:
        compute(name)
