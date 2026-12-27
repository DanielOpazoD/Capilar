"""Repetir exactamente la admisión de Capilar 37 con su propia vista temporal."""
import json
import sys
import time
import torch
import numpy as np
import politica36
import politica37
from inferir36 import score
from inferir37 import initial_frame, stability, batch
from banco38 import ROOT, stream


def before(x,meta,reference,strict=False):
    q = {k:float(v[0]) for k,v in score(x[None,:106]).items()}
    b = politica36.decision(q,politica36.load())
    p = politica37.policy()
    z = {}
    if 'final' not in b and not politica37.filter_base(q,b):
        q.update(stability(x[:106],meta,reference()))
        if politica37.check(q,p['strict'] if strict else p['rest']):
            z = batch(x[None,:106])[0]
    return politica37.decision(q,z,p,'estricto' if strict else 'principal'),q


def save(bank):
    if bank=='curso':
        raise ValueError(bank)
    p = politica37.policy()
    dest = ROOT/(bank+'-37.jsonl')
    anchor = None
    ref = None
    def flush(buf,f):
        nonlocal ref,anchor
        inputs = [x[:106] for r,x in buf if x is not None]
        values = score(np.stack(inputs)) if inputs else {}
        j = 0
        pending,sequence = [],[]
        for row,x in buf:
            q = dict(reason=row['reason'])
            needs = False
            if x is not None:
                q = {k:float(v[j]) for k,v in values.items()}
                j += 1
                b = politica36.decision(q,politica36.load())
                if 'final' not in b and not politica37.filter_base(q,b):
                    if row['key']!=anchor:
                        anchor = row['key']
                        ref = initial_frame(ROOT/bank/'clips'/(anchor+'.mp4'))
                    q.update(stability(x[:106],row,ref))
                    if politica37.check(q,p['rest']):
                        needs = True
                        pending.append(x[:106])
            sequence.append((row,q,needs))
        results = iter(batch(np.stack(pending)) if pending else [])
        for row,q,needs in sequence:
            z = next(results) if needs else {}
            obj = dict(key=row['key'],label=row['label'],q=q,out=politica37.decision(q,z,p))
            print(json.dumps(obj,allow_nan=False),file=f)
        buf.clear()
    buf = []
    start = time.monotonic()
    with dest.with_suffix('.part').open('w') as f:
        for i,(r,x) in enumerate(stream(bank,wait=True),1):
            buf.append((r,x))
            if len(buf)==64:
                flush(buf,f)
            if i%512==0:
                print(bank,i,round(time.monotonic()-start,1),flush=True)
        flush(buf,f)
    dest.with_suffix('.part').replace(dest)
    print(bank,'completo',flush=True)


def paired(bank):
    it = iter(map(json.loads,(ROOT/(bank+'-37.jsonl')).read_text().splitlines()))
    for r,x in stream(bank):
        item = next(it)
        assert (item['key'],item['label'])==(r['key'],r['label'])
        yield r,item['out'],item['q'],x
    assert next(it,None) is None


if __name__=='__main__':
    torch.set_num_threads(1)
    for name in sys.argv[1:]:
        save(name)
