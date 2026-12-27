"""Enlace en el laboratorio. Verificar que cada resultado pertenece al MP4 y corte correctos."""
import csv
import json
import sys
import numpy as np
import torch
from escenarios36 import ROOT,LABELS,load,seeds
from inferir36 import score


def rows(bank,with_data=False):
    for s in seeds(bank):
        for r in load(bank,s):
            path=ROOT/bank/'datos'/(r['key']+'.npz')
            with np.load(path) as f:
                assert str(f['digest'])==r['sha256']
                records=json.loads(str(f['records']))
                assert [z['label'] for z in records]==LABELS
                mats=iter(f['matrices']) if with_data else None
            for rec in records:
                info=dict(group=s,key=r['key'],kind=r['kind'],T=r['T'] or 0.,rest=r['t99'] or 0.,
                          start=r['start'],duration=(rec['count']-1)/r['fps']-r['start'],
                          glove=r['glove'],fingers=r['n'],neighbor=r['neighbor'],intense=r['intense'],
                          stratum=r['stratum'],slot=r['slot'],**rec)
                yield info,next(mats) if with_data and not rec['reason'] else None
            if with_data:
                assert next(mats,None) is None


def compute(bank):
    path=ROOT/(bank+'.jsonl')
    def flush(batch,f):
        if not batch:
            return
        out=score(np.stack([x for _,x in batch]))
        for i,(r,_) in enumerate(batch):
            item=dict(key=r['key'],label=r['label'],values={k:float(v[i]) for k,v in out.items()})
            print(json.dumps(item,allow_nan=False),file=f)
        batch.clear()
    a=[]
    with path.with_suffix('.part').open('w') as f:
        for r,x in rows(bank,True):
            if x is not None:
                a.append((r,x))
                if len(a)==64:
                    flush(a,f)
        flush(a,f)
    path.with_suffix('.part').replace(path)
    print(bank,'predicción lista',flush=True)


def gather(bank,reference=False):
    entries=iter(map(json.loads,(ROOT/(bank+'.jsonl')).read_text().splitlines()))
    result=[]
    cache={}
    for r,_ in rows(bank):
        if not r['reason']:
            prediction=next(entries)
            assert (r['key'],r['label'])==(prediction['key'],prediction['label'])
            r.update(prediction['values'])
        if reference:
            k=r['key']
            if k not in cache:
                cache[k]=json.loads((ROOT/bank/'referencia'/(k+'.json')).read_text())
            r.update(cache[k][r['label']])
        result.append(r)
    assert next(entries,None) is None
    return result


if __name__=='__main__':
    torch.set_num_threads(2)
    for b in sys.argv[1:]:
        compute(b)
