"""Reabrir videos y verificar el sello temporal con dos intervenciones físicas."""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import time
import json
import tempfile
from pathlib import Path
import torch
import numpy as np
from banco45 import ROOT,BANK,decode,initial_frame,save
from analizar45 import process_video
from politica45 import config
from espacial44 import identity
from referencia36 import cut
from examen45 import check


def audit(row):
    torch.set_num_threads(1)
    cfg = config()
    base = ROOT/row['bank']
    known = row['predictions']['45']['value']
    path = base/'clips'/(row['key']+'.mp4')
    t,im,raw = decode(path)
    rest = initial_frame(path)
    def reread(t,im,raw,rest):
        steps = process_video(t,im,raw,rest,cfg)
        return steps[-1]['event'] if steps else None
    def agrees(e):
        return bool(e and all(e[k]==known[k] for k in ('at','onset','contact','branch','radius'))
             and max(abs(e[k]-known[k]) for k in ('t90','interval','instant'))<1.e-4)
    n = int(np.searchsorted(t,known['at']+1.e-7,side='right'))
    assert abs(t[n-1]-known['at'])<.001 and n<len(t)
    full = reread(t,im,raw,rest)
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp)/'corte.mp4'
        cut(path,file,n)
        shortened = decode(file)
        assert len(shortened[0])==n
        short = reread(*shortened,initial_frame(file))
    im[n:] = 255
    raw[n:] = 255.
    tail = reread(t,im,raw,rest)
    errors = [abs(e['t90']-known['t90']) for e in (full,short,tail) if e]
    return dict(key=row['key'],matches=agrees(full),shortened=agrees(short),tail=agrees(tail),
                max_t=max(errors,default=None),identity=identity(row,known))


def run(name):
    base = ROOT/name
    rows = json.loads((base/'resultados.json').read_text())
    jobs = [r for r in rows if r['predictions']['45']['value']]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','6'))) as pool:
        results = []
        for i,a in enumerate(pool.map(audit,jobs),1):
            results.append(a)
            if i%8==0 or i==len(jobs):
                print(name,i,len(jobs),round(time.monotonic()-start,1),flush=True)
    save(base/'auditoria.json',results)
    print({k:sum(v[k] for v in results) for k in ('matches','shortened','tail')},flush=True)


if __name__=='__main__':
    check()
    for bank in sys.argv[1:] or BANK:
        run(bank)
