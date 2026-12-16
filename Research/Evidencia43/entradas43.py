"""Ensambla las mediciones de cada visita sin consultar la etiqueta del video."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import time
import sys
import numpy as np
from banco43 import ROOT,save,AXIS
from integral43 import integral
from evidencia43 import evidence
from mapas43 import data,HISTORY,DEV,CAL,TEST
from referencia41 import source
from suave43 import cases


def add(x,grid,levels):
    x['signal'] = evidence(levels)
    if 'net' in x and x['q']['witness']>1. and x['q']['signal']>1.5:
        x['phys'] = integral(grid)
    else:
        x['phys'] = None
    if not x['signal'] or 'net' not in x:
        return
    idx = (levels[:,0]>.5)&(AXIS>=.65-1.e-6)
    t,d = AXIS[idx],levels[idx,1]
    # Prueba de color en torno al instante que proponen los relojes heredados.
    clock = .5*(x['color']['t']+x['net']['tt'])
    for tag,dt in [('left',-1.25),('center',0.),('right',1.25)]:
        mask = abs(t-clock-dt)<=.65
        x['signal'][tag] = float(np.median(d[mask])) if mask.any() else None


def current(name):
    if name=='suave':
        return ROOT/'suave'/'mallas',cases()
    if name=='examen43':
        return ROOT/'examen/mallas',data(name)
    if name=='piloto':
        return ROOT/'piloto',data(name)
    if name in HISTORY:
        return source(name)[0]/'vistas',data(name)
    raise ValueError(name)


def compute(name):
    folder,rows = current(name)
    out = ROOT/'entradas'/name
    out.mkdir(parents=True,exist_ok=True)
    specs = []
    start = time.monotonic()
    for r,seq in rows:
        path = out/(r['key']+'.json')
        if not path.is_file():
            with np.load(folder/(r['key']+'.npz'),allow_pickle=False) as f:
                it = iter(f['x'])
                for x in seq:
                    if not x['m']['reason']:
                        add(x,next(it),x.pop('levels'))
                assert next(it,None) is None
            save(path,seq)
        specs.append(r)
    save(out/'lista.json',specs)
    print(name,len(specs),round(time.monotonic()-start,1),flush=True)


def load(name):
    folder = ROOT/'entradas'/name
    for r in json.loads((folder/'lista.json').read_text()):
        yield r,json.loads((folder/(r['key']+'.json')).read_text())


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        list(pool.map(compute,sys.argv[1:] or HISTORY))
