"""Caché del comparador congelado. No decide ni conoce la verdad."""
import json
import sys
import numpy as np
import torch
from banco37 import ROOT, stream
from inferir36 import score


def save(bank, wait=False):
    def flush(batch, f):
        values = score(np.stack([x for _,x in batch]))
        for i,(r,_) in enumerate(batch):
            row = dict(key=r['key'], label=r['label'], values={k:float(v[i]) for k,v in values.items()})
            print(json.dumps(row, allow_nan=False), file=f)
        batch.clear()
    batch = []
    path = ROOT/(bank+'-36.jsonl')
    with path.with_suffix('.part').open('w') as f:
        for row,x in stream(bank, wait):
            if x is not None:
                batch.append((row,x))
                if len(batch) == 48:
                    flush(batch,f)
        if batch:
            flush(batch,f)
    path.with_suffix('.part').replace(path)
    print(bank, 'referencia disponible', flush=True)


def paired(bank):
    it = iter(map(json.loads,(ROOT/(bank+'-36.jsonl')).read_text().splitlines()))
    for row,x in stream(bank):
        if x is None:
            yield row, dict(reason=row['reason']), None
        else:
            q = next(it)
            assert (q['key'],q['label']) == (row['key'],row['label'])
            yield row,q['values'],x
    assert next(it,None) is None


if __name__ == '__main__':
    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        save(name)
