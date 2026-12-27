"""Etiquetas ópticas de dos MP4. El segundo MP4 jamás se entrega al lector."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import os
import time
import numpy as np
import torch
from observar38 import AXIS,anatomy,decode,extend,paired,sampled,supported,BUILD
from banco40 import curve
from banco41 import ROOT
from representacion40 import CORE

OLD = BUILD/'r39'
TEACH = ('prueba','borde','replica','estres','ultima','retoC','riesgo')


def decode_checked(folder,r):
    path = folder/'clips'/(r['key']+'.mp4')
    if sha256(path.read_bytes()).hexdigest()!=r['sha256']:
        raise ValueError('MP4 distinto al registrado')
    return decode(path)


def identical(r,c):
    # Incluidos la iluminación, el dedo vecino, el operador y el muestreo del sensor.
    return all(r[k]==c[k] for k in r if k not in {'T','key','kind','rest','sha256','t99'})


def coordinates(t,small,n):
    try:
        o,reason,_ = anatomy(sampled(t[:n],small[:n]),BUILD/'r32',eligible=supported)
        if o is not None and not reason:
            return o
    except (ValueError,IndexError):
        pass
    return None


def grid(t,frames,n,track):
    return extend(paired(t[:n],frames[:n],track,with_legacy=False))


def job(p):
    torch.set_num_threads(1)
    folder = p.parent
    dest = ROOT/'enseñanza'/p.with_suffix('.npz').name
    if dest.exists():
        return
    specs = json.loads(p.read_text())
    control = next(r for r in specs if r['kind']=='control')
    tc,_,counter = decode_checked(folder,control)
    out = []
    for r in specs:
        if r['kind']=='control':
            continue
        t,im,full = decode_checked(folder,r)
        assert np.array_equal(t,tc)
        matched = identical(r,control)
        if not r.get('slot'):
            assert matched
        # Ventanas variables durante formación. Se repite el registro si falla.
        for tick in (40,26,18):
            n = np.searchsorted(t,tick+1.e-7,side='right')
            o = coordinates(t,im,n)
            if not o or abs(o['onset']-r['start'])>.25:
                continue
            try:
                x = grid(t,full,n,o)
                y = grid(tc,counter,n,o) if matched else np.zeros_like(x)
            except (ValueError,IndexError):
                continue
            if x[:,-1].sum()<16:
                continue
            axis = AXIS.astype(float)+o['onset']-r['start']
            out.append((x,y,r['T'] or 0.,curve(axis,r),int(matched),int(r['seed'])))
            break
    with dest.with_suffix('.part').open('wb') as f:
        if out:
            x,y,t,d,m,g = map(np.asarray,zip(*out))
            np.savez(f,x=x,y=y,t=t,d=d,m=m,g=g)
        else:
            np.savez(f,t=[])
    dest.with_suffix('.part').replace(dest)


if __name__=='__main__':
    (ROOT/'enseñanza').mkdir(parents=True,exist_ok=True)
    paths = [p for b in TEACH for p in sorted((OLD/b).glob('*.json')) if p.stem.isdecimal()]
    assert len(paths)==len({p.stem for p in paths})==916
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        for i,_ in enumerate(pool.map(job,paths),1):
            if i%50==0 or i==len(paths):
                print(i,len(paths),round(time.monotonic()-start,2),flush=True)
