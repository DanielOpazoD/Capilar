"""Escribir predicciones sin cargar ninguna etiqueta del examen."""
import json
from pathlib import Path
import sys
import joblib
import torch
from datos28 import TOTAL,run,features
from evaluar26 import read
from selector28 import score
from relojes28 import attach
from veto28 import attach as guard


def infer(h,z,s):
    records=read(h/(s+'-expertos.jsonl'),TOTAL[s])
    rows=[dict(key=k,hash=p['hash'],p=p) for k,p in records.items()]
    keys,hashes,x=features(h,s)
    for k,a,v in zip(keys,hashes,x,strict=True):
        if records[k]['hash']!=a:
            raise ValueError('Huella óptica')
    bykey={k:a for k,a in zip(keys,x,strict=True)}
    for r in rows:
        if 'combined' in r['p']:
            r['optics']=bykey[r['key']]
    attach(h,s,rows)
    params=json.loads((h/'modelo.json').read_text())
    score(joblib.load(h/'selector.joblib'),params,rows)
    guard(h,z,s,rows)
    with (h/s/'pred28.jsonl').open('x') as f:
        for r in rows:
            print(json.dumps(r['p'],allow_nan=False),file=f)
    print('Cerrado',s,len(rows),flush=True)


if __name__=='__main__':
    torch.set_num_threads(3)
    h,z=map(Path,sys.argv[1:3])
    for split in sys.argv[3:]:
        run(h,z,split)
        infer(h,z,split)
