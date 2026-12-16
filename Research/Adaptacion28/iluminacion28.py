"""Estimar los relojes de luz por separado, sin usar tiempos reales en inferencia."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import interp1d
from scipy.ndimage import gaussian_filter1d
from optica27 import density,INNER,OUTER,valid,AXIS
from transferir28 import off_axis


def fields(rgb,t):
    tail=t>=t[-1]-1.4
    log,ok,base=density(rgb,tail)
    shape=log.shape[1]
    inner=INNER if shape==25 else np.array([j*9+i for j in range(3) for i in range(2,7)])
    outer=np.setdiff1d(np.arange(shape),inner)
    linear=np.exp(2.2*base)*np.expm1(2.2*log)
    parts=[]
    for v in [log,linear,off_axis(log)]:
        a,b=v[:,inner].mean(1),v[:,outer].mean(1)
        parts.extend([a,b,a-b,v.std(1),v.max(1),v.min(1)])
        if shape==27:
            parts.extend([v[:,i:i+9].mean(1) for i in range(0,27,9)])
        else:
            parts.extend([v[:,i:i+5].mean(1) for i in (0,10,20)])
    parts.append(ok.mean(1))
    z=gaussian_filter1d(np.column_stack(parts),.70,axis=0)
    return interp1d(t,z,axis=0,bounds_error=False,fill_value=(z[0],z[-1]))(AXIS).astype('f')


def pair(o):
    return np.stack([fields(o['aligned'],o['t']),fields(o['shaft'][:,:27],o['t'])])


def one(path):
    with np.load(path) as f:
        o=dict(f)
    if not valid(o):
        return None
    return path.stem,str(o['digest']),pair(o)


def extract(h,root,s):
    paths=sorted((root/s/'cache').glob('*.npz'))
    if not paths:
        raise ValueError('No hay imágenes')
    with ProcessPoolExecutor(5) as pool:
        rows=[v for v in pool.map(one,paths,chunksize=6) if v is not None]
    keys,hashes,x=zip(*rows)
    with (h/(s+'-par.npz')).open('xb') as f:
        np.savez(f,keys=keys,hashes=hashes,x=np.stack(x))
    print(s,len(x),x[0].shape,flush=True)


if __name__=='__main__':
    for s in sys.argv[3:]:
        extract(Path(sys.argv[1]),Path(sys.argv[2]),s)
