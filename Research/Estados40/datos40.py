"""Supervisar la fase y la disminución reciente del déficit sin conocer el desenlace posterior."""
import json
import time
import sys
import numpy as np
from aprender40 import inputs,TRAIN
from banco40 import ROOT,curve
from representacion40 import optics,AXIS


def prepare(name):
    if name not in TRAIN:
        raise ValueError(name)
    dst = ROOT/(name+'.npz')
    if dst.is_file():
        return
    start = time.monotonic()
    traces,targets = [],[]
    for spec,m,x,_ in inputs(name):
        # Alinear las etiquetas a la hora del simulador. Un error de retirada
        # no cambia por arte de magia el estado del tejido en un cuadro dado.
        offset = m['onset']-spec['start']
        if abs(offset)>.25 or x[:,-1].sum()<16:
            continue
        t = spec['T'] or 0.
        d = curve(AXIS.astype(float)+offset,spec)
        before = curve(AXIS.astype(float)+offset-2.,spec)
        flag = int(spec['kind']=='control')
        assert np.isfinite(d).all()
        targets.append((spec['seed'],t,flag,d,before))
        traces.append(x)
    ids,t,empty,d,before = zip(*targets,strict=True)
    x = np.stack(traces)
    v = np.concatenate([optics(x[i:i+32]) for i in range(0,len(x),32)])
    assert np.isfinite(v).all()
    with dst.with_suffix('.part').open('wb') as f:
        np.savez(f,z=v,mask=x[:,:,-1],t=np.array(t,'f'),empty=np.array(empty,'f'),d=np.array(d,'f'),
                 before=np.array(before,'f'),family=np.array(ids))
    dst.with_suffix('.part').replace(dst)
    print(name,len(t),len(set(ids)),sum(empty),sum(a==0 for a in t)-sum(empty),
          v.shape,round(time.monotonic()-start,1),flush=True)


if __name__=='__main__':
    for bank in sys.argv[1:]:
        prepare(bank)
