"""Guardar contrastes dentro de una visita. Matrices separadas de los metadatos del generador."""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import time
import numpy as np
import torch
from entradas43 import ROOT,HISTORY,load as original
from referencia41 import source
from incremento43 import AXIS,digest,increments


def folder(name):
    if name in ('suave','examen43'):
        return ROOT/('suave' if name=='suave' else 'examen')/'mallas'
    if name=='piloto':
        return ROOT/'piloto'
    return source(name)[0]/'vistas'


def compute(name):
    torch.set_num_threads(1)
    base = folder(name)
    dest = ROOT/'diferencias'/name
    dest.mkdir(exist_ok=True,parents=True)
    start = time.monotonic()
    for i,(r,seq) in enumerate(original(name),1):
        path = dest/(r['key']+'.npy')
        if path.exists():
            continue
        with np.load(base/(r['key']+'.npz'),allow_pickle=False) as f:
            groups = increments(f['x'])
            assert len(groups)==sum(not x['m']['reason'] for x in seq)
            a = np.zeros((len(groups),len(AXIS),4),dtype='f')
            for j,g in enumerate(groups):
                if g is not None:
                    a[j,:len(g)] = g
        with path.with_suffix('.part').open('wb') as fp:
            np.save(fp,a,allow_pickle=False)
        path.with_suffix('.part').replace(path)
    print(name,i,round(time.monotonic()-start,1),flush=True)


def load(name):
    root = ROOT/'diferencias'
    assert (root/'firma').read_text()==digest()
    for r,seq in original(name):
        data = iter(np.load(root/name/(r['key']+'.npy'),allow_pickle=False))
        for x in seq:
            if not x['m']['reason']:
                z = next(data)
                x['inc'] = z[z[:,0]>0.]
        assert next(data,None) is None
        yield r,seq


if __name__=='__main__':
    dest = ROOT/'diferencias'/'firma'
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not dest.exists():
        dest.write_text(digest())
    assert digest()==dest.read_text()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        list(pool.map(compute,sys.argv[1:] or HISTORY))
