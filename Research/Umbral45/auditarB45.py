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
from examenB45 import fingerprint
from analizarB45 import measure,matches,ARMS


def work(r):
    torch.set_num_threads(1)
    path = ROOT/'gradual'/'clips'/(r['key']+'.mp4')
    known = {k:r['predictions'][k]['value'] for k in ARMS if r['predictions'][k]['value']}
    t,im,raw = decode(path)
    rest = initial_frame(path)
    full = measure(t,im,raw,rest)
    result = []
    for tick in sorted({v['at'] for v in known.values()},reverse=True):
        n = int(np.searchsorted(t,tick+1.e-7,side='right'))
        assert abs(t[n-1]-tick)<.001 and n<len(t)
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp)/'corte.mp4'
            cut(path,file,n)
            shortened = decode(file)
            assert len(shortened[0])==n
            short = measure(*shortened,initial_frame(file))
        im[n:] = 255
        raw[n:] = 255.
        altered = measure(t,im,raw,rest)
        for k,e in known.items():
            if tick!=e['at']:
                continue
            diff = [abs(x[k]['t90']-e['t90']) for x in (full,short,altered) if x[k]]
            result.append(dict(key=r['key'],model=k,matches=matches(e,full[k]),shortened=matches(e,short[k]),
                     tail=matches(e,altered[k]),max_t=max(diff,default=None),identity=identity(r,e)))
    return result


if __name__=='__main__':
    fingerprint()
    base = ROOT/'gradual'
    rows = json.loads((base/'variante.json').read_text())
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
