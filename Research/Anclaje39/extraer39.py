"""Cache local por MP4. Un registro independiente por instante completo."""
from concurrent.futures import ProcessPoolExecutor
import os
import time
import json
import sys
import numpy as np
import torch
from banco38 import ROOT as OLD
from prefijos39 import ROOT,recorded,AXIS


def folder(bank):
    return OLD/bank/'clips' if bank in ('ajuste','curso','examen','horizontes','replica','reto') else ROOT/bank/'clips'


def extract(arg):
    bank,path = arg
    dest = ROOT/bank/'series'/(path.stem+'.npz')
    if dest.exists():
        return
    torch.set_num_threads(1)
    rest,stream = recorded(path)
    rows,buffer = [],[]
    for tick,meta,x in stream:
        rows.append(dict(tick=tick,**meta))
        if x is not None:
            buffer.append(x)
    assert rest is not None
    with dest.with_suffix('.part').open('wb') as out:
        np.savez(out,rest=rest,rows=json.dumps(rows,allow_nan=False),
                 x=np.stack(buffer) if buffer else np.empty((0,len(AXIS),265),'f'))
    dest.with_suffix('.part').replace(dest)


def series(path):
    with np.load(path) as data:
        inputs = iter(data['x'])
        rest = data['rest']
        for r in json.loads(str(data['rows'])):
            yield r,next(inputs) if not r['reason'] else None,rest
        assert next(inputs,None) is None


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
        for b in sys.argv[1:]:
            (ROOT/b/'series').mkdir(parents=True,exist_ok=True)
            files = list(sorted(folder(b).glob('*.mp4')))
            assert len(files)>0
            start = time.monotonic()
            for i,_ in enumerate(pool.map(extract,[(b,p) for p in files]),1):
                if i%10==0 or i==len(files):
                    print(b,i,round(time.monotonic()-start,1),flush=True)
