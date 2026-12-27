"""Remuestreo fijo en segundos. La malla conserva únicamente señales observables."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from simular35 import ROOT,SETS
from rejilla34 import storage as old,source as previous

AXIS=np.arange(106,dtype='f')*.20+.25
TRAIN=('forma30','curso','aprende','contraste','aula','gemelos','forma')
DEV=('elige','ajusta')
TEST=('examen','reto')


def storage(bank):
    return ROOT if bank in SETS else old(bank)


def source(bank):
    return ROOT/bank if bank in SETS else previous(bank)


def grid(o,*,minimum=9.99,samples=36):
    t=np.asarray(o['t'])
    if t.ndim!=1 or len(t)<24 or t[-1]<minimum or t[0]>.85 or not np.all(np.diff(t)>0):
        raise ValueError('Trayectoria insuficiente')
    use=t<=21.45
    t=t[use]
    rgb=o['a'][use].reshape(len(t),261)
    xy=o['xy'][use]
    y=np.column_stack([rgb/255.,(xy-xy[0])/max(1.,float(o['tip'][2])),o['quality'][use]]).astype('f')
    y=gaussian_filter1d(y,.87,axis=0,mode='nearest')
    j=np.searchsorted(t,AXIS).clip(1,len(t)-1)
    w=np.clip((AXIS-t[j-1])/(t[j]-t[j-1]),0.,1.).astype('f')[:,None]
    a=y[j-1]*(1.-w)+y[j]*w
    seen=(np.minimum(abs(t[j]-AXIS),abs(t[j-1]-AXIS))<.12)&(AXIS<=t[-1]+1.e-5)&(AXIS>=t[0]-1.e-5)
    if seen.sum()<samples or not np.isfinite(a).all():
        raise ValueError('Color o soporte insuficiente')
    return np.column_stack([a,seen]).astype('f')


def one(item):
    file,digest=item
    with np.load(file) as f:
        if str(f['digest'])!=digest or str(f['reason']):
            raise ValueError('Trayectoria no reproducible')
        return grid(f)


def fields(bank):
    path=storage(bank)
    with np.load(path/'series'/(bank+'.npz')) as f:
        ix=f['reasons']==''
        keys=f['keys'][ix]
        hashes=f['hashes'][ix]
    jobs=[(path/'trazas'/bank/(k+'.npz'),h) for k,h in zip(keys,hashes,strict=True)]
    dest=ROOT/'campos'
    dest.mkdir(exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        x=np.stack(list(pool.map(one,jobs,chunksize=16)))
    with (dest/(bank+'.part')).open('wb') as f:
        np.savez(f,keys=keys,hashes=hashes,x=x)
    (dest/(bank+'.part')).replace(dest/(bank+'.npz'))
    print(bank,len(x),'trayectorias',flush=True)


def read(bank):
    with np.load(ROOT/'campos'/(bank+'.npz')) as f:
        return f['keys'],f['hashes'],f['x']


if __name__=='__main__':
    for name in sys.argv[1:]:
        fields(name)
