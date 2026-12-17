"""Reproducibilidad del cierre sobre el archivo completo y dos ediciones de su futuro."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import tempfile
import time
import torch
import numpy as np
from banco45 import ROOT,save,decode,initial_frame
from referencia36 import cut
from espacial44 import identity
import sys
from analizarB45 import matches
from analizarD45 import measure
from examenD45 import check
def arms(name):
    return ('45','45B','45D','45E') if name=='final' else ('45','45B','45D')


def work(r):
    torch.set_num_threads(1)
    ARMS = arms(r['bank'])
    path = ROOT/r['bank']/'clips'/(r['key']+'.mp4')
    known = {k:r['predictions'][k]['value'] for k in ARMS if r['predictions'][k]['value']}
    t,im,raw = decode(path)
    rest = initial_frame(path)
    full = measure(t,im,raw,rest,'45E' in ARMS)
    result = []
    for tick in sorted({v['at'] for v in known.values()},reverse=True):
        n = int(np.searchsorted(t,tick+1.e-7,side='right'))
        assert abs(t[n-1]-tick)<.001 and n<len(t)
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp)/'corte.mp4'
            cut(path,file,n)
            shortened = decode(file)
            assert len(shortened[0])==n
            short = measure(*shortened,initial_frame(file),'45E' in ARMS)
        im[n:] = 255
        raw[n:] = 255.
        altered = measure(t,im,raw,rest,'45E' in ARMS)
        for k,e in known.items():
            if tick!=e['at']:
                continue
            diff = [abs(x[k]['t90']-e['t90']) for x in (full,short,altered) if x[k]]
            result.append(dict(key=r['key'],model=k,matches=matches(e,full[k]),shortened=matches(e,short[k]),
                     tail=matches(e,altered[k]),max_t=max(diff,default=None),identity=identity(r,e)))
    return result


if __name__=='__main__':
    check()
    name = sys.argv[1] if len(sys.argv)>1 else 'umbral'
    assert name in ('umbral','replica','final')
    ARMS = arms(name)
    if name=='final':
        from examenE45 import check as verify
        verify()
    base = ROOT/name
    rows = json.loads((base/'resultados.json').read_text())
    jobs = [r for r in rows if any(r['predictions'][k]['value'] for k in ARMS)]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        result = []
        for i,items in enumerate(pool.map(work,jobs),1):
            result.extend(items)
            if i%8==0 or i==len(jobs):
                print(i,len(jobs),round(time.monotonic()-start,1),flush=True)
    save(base/'auditoria.json',result)
    print({k:sum(v[k] for v in result) for k in ('matches','shortened','tail')},len(result))
