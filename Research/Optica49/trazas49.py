"""Bloques de muestras alineadas. El reloj solo recibe imágenes tras la retirada."""
import numpy as np
from observar48 import checkpoint
from banco45 import load_track
from tejido48 import EPS

TIMES = .6+.3*np.arange(31)
INNER = np.array([6,7,8,11,12,13,16,17,18])
CROSS = np.array([2,7,10,11,12,13,14,17,22])

def frame(z):
    end = checkpoint(z)
    if end is None:
        return
    m = z['m']
    time = z['at']-m['onset']
    good = (time>=.45)&(z['at']<=end+EPS)&(z['support']>=.4)&(z['spread']<1.25)
    ids = np.flatnonzero(good)
    if len(ids)<72 or time[ids[0]]>.8 or time[ids[-1]]<9.45 or np.diff(time[ids]).max()>.55:
        return
    rgb = z['rgb'][ids,:86]
    if not np.isfinite(rgb).all():
        return
    # El soporte incluye todos los cuadros del bloque. En un hueco pequeño
    # se repite el más próximo y se registra una observación sin cobertura.
    ix = np.argsort(np.abs(time[ids][None,:]-TIMES[:,None]),axis=1)[:,:3]
    distance = abs(time[ids][ix]-TIMES[:,None])
    ix = np.where(distance<=.19,ix,ix[:,:1])
    data = np.median(rgb[ix],axis=1)
    if z.get('rest') is not None and z['rest_support']>=.38 and np.isfinite(z['rest']).all():
        rest = np.asarray(z['rest'][:86],dtype='f')
    else:
        rest = np.zeros_like(data[0])
    return dict(rgb=data.astype('f'),rest=rest,at=end,onset=float(m['onset']),
           quality=np.array([np.mean(distance<=.19),np.median(z['support'][ids]),
               np.median(z['spread'][ids]),np.median(np.abs(np.diff(rgb[:,:25],axis=0))),
               np.mean(rgb[:,:25]>.975),m['confidence']],dtype='f'))

def extract(job):
    folder,key = job
    z = load_track(folder/(key+'.npz'))
    return frame(z) if z else None
