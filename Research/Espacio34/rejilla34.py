"""Serie registrada de las dos mallas de color, falange y fondo. No usa etiquetas."""
from concurrent.futures import ProcessPoolExecutor
import os
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from extraer33 import ROOT as PREV,BUILD,source as original

ROOT=BUILD/'r34'
NEW={'aula','seleccion','calibracion','prueba','desafio','transferencia','gemelos','replica','adversos'}
N=72
HORIZON=14.


def storage(bank):
    return ROOT if bank in NEW else PREV


def source(bank):
    return ROOT/bank if bank in NEW else original(bank)


def grid(o):
    t=o['t']
    valid=t<=HORIZON+1e-6
    t=t[valid]
    if len(t)<24 or np.diff(t).min()<=0 or t[-1]<9.95:
        raise ValueError('Seguimiento insuficiente')
    # La serie ya está registrada por movimiento. No usar ningún cuadro posterior al horizonte.
    v=o['a'][valid].astype('f')
    rgb=np.log(np.clip(v/255.,.03,.98))
    xy=o['xy'][valid]
    shift=(xy-xy[:1])/max(1.,float(o['tip'][2]))
    axis=np.linspace(.30,13.70,N)
    idx=np.searchsorted(t,axis).clip(1,len(t)-1)
    f=((axis-t[idx-1])/(t[idx]-t[idx-1])).clip(0.,1.)[:,None].astype('f')
    y=np.column_stack([rgb.reshape(len(t),-1),shift,o['quality'][valid]]).astype('f')
    smooth=gaussian_filter1d(y,.88,axis=0,mode='nearest')
    seq=(1.-f)*smooth[idx-1]+f*smooth[idx]
    ok=(np.minimum(abs(axis-t[idx-1]),abs(axis-t[idx]))<.12)&(axis>=t[0]-1.e-5)
    if ok.mean()<.68 or not np.isfinite(seq).all():
        raise ValueError('Malla no utilizable')
    return np.column_stack([seq,ok,axis]).astype('f')


def one(job):
    file,digest=job
    with np.load(file) as o:
        if str(o['digest'])!=digest or str(o['reason']):
            raise ValueError('Trayectoria no reproducible')
        return grid(o)


def build(bank):
    base=storage(bank)
    with np.load(base/'series'/(bank+'.npz')) as f:
        ix=f['reasons']==''
        keys=f['keys'][ix]
        hashes=f['hashes'][ix]
    target=ROOT/'mallas'
    target.mkdir(exist_ok=True)
    files=[(base/'trazas'/bank/(k+'.npz'),d) for k,d in zip(keys,hashes,strict=True)]
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        data=np.stack(list(pool.map(one,files,chunksize=12)))
    with (target/(bank+'.part')).open('wb') as f:
        np.savez(f,keys=keys,hashes=hashes,grid=data)
    (target/(bank+'.part')).replace(target/(bank+'.npz'))
    print(bank,len(keys),'terminado',flush=True)


def inputs(bank):
    with np.load(ROOT/'mallas'/(bank+'.npz')) as f:
        return f['keys'],f['hashes'],f['grid']


if __name__=='__main__':
    for name in sys.argv[1:]:
        build(name)
