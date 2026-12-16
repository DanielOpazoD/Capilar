"""Descriptores de vídeo por instante. Ninguno recibe el generador o sus etiquetas."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import interp1d
from scipy.ndimage import gaussian_filter1d
from estado25 import invert


def valid(o):
    if 't' not in o:
        return False
    t = o['t']
    return (len(t)>=24 and np.isfinite(t).all() and t[0]<=.85 and t[-1]>=10
            and np.all((np.diff(t)>0)&(np.diff(t)<=.85)))


def observations(o):
    # La traslación medida se aplica ya al muestrear. La ronda 25 encontró
    # que la segunda corrección de posición podía deteriorar el seguimiento.
    s = invert(o,motion=False)
    t = o['t']
    base = s['base']
    delta = s['delta']
    residual = delta-s['exposure'][:,None,:]*base
    corrected = residual-s['glint'][:,:,None]*s['hue']
    optical = np.log1p(np.clip(corrected/(base+.017),-.84,6))
    # Centro y anillo muestreados sobre las mismas coordenadas anatómicas.
    inner = np.array([6,7,8,11,12,13,16,17,18])
    ring = np.setdiff1d(np.arange(25),inner)
    parts = [s['raw'][:,None],s['exposure'],s['bg']]
    # El primer canal conserva la solución física para auditoría.
    for region in (inner,ring,np.arange(25,61)):
        col = optical[:,region]
        spec = s['glint'][:,region]
        colour = delta[:,region]
        mean = np.mean(col,axis=1)
        parts.extend((colour.mean(axis=1),mean,np.std(col,axis=1),
                      spec.mean(axis=1,keepdims=True),spec.max(axis=1,keepdims=True),
                      np.mean(abs(s['residual'][:,region]),axis=1)))
    # Contraste entre zonas bajo diferentes hipótesis de respuesta tonal.
    data = np.concatenate([o['aligned'],o['shaft']],axis=1)/255.
    tail = t>t[-1]-1.4
    for exponent in (1.,2.2):
        signal = data**exponent
        difference = signal-np.median(signal[tail],axis=0)
        pupil = difference[:,:25]
        lower = difference[:,25:]
        d = pupil-np.median(lower,axis=1)[:,None,:]
        chroma = d[:,:,1]-d[:,:,0]
        parts.extend((d.mean(axis=1),np.std(d,axis=1),
                      np.quantile(chroma,[.15,.50,.85],axis=1).T,
                      chroma[:,inner].mean(axis=1,keepdims=True)-chroma[:,ring].mean(axis=1,keepdims=True)))
    # Contraste cromático con el testigo más próximo a la misma columna.
    far = optical[:,25:].reshape(len(t),4,9,3)
    far = np.median(far,axis=1)[:,2:7]
    local = optical[:,:25].reshape(len(t),5,5,3).mean(axis=1)
    diff = (local-far)
    parts.extend((diff.mean(axis=1),diff.std(axis=1),s['observed'],o['quality'][:,None],
                  s['saturation'][:,None]))
    X = np.column_stack(parts)
    # Expresar tiempo en segundos. No usar relleno artificial al final.
    X = gaussian_filter1d(X,.65,axis=0)
    X -= np.median(X[tail],axis=0)
    axis = np.arange(0,12.51,.0625)
    return interp1d(t,X,axis=0,bounds_error=False,fill_value=(X[0],X[-1]))(axis).astype('f')


def encode(path):
    with np.load(path) as f:
        o = dict(f)
    if not valid(o):
        return None
    return path.stem,str(o['digest']),observations(o)


def cache(root,split,src=None):
    src = src or root
    files = sorted((src/split/'cache').glob('*.npz'))
    if not files:
        raise ValueError('No hay observaciones')
    with ProcessPoolExecutor(7) as pool:
        triples = [r for r in pool.map(encode,files,chunksize=5) if r is not None]
    keys,hashes,x = zip(*triples)
    np.savez(root/(split+'.npz'),keys=keys,hashes=hashes,x=np.stack(x))
    print(split,len(keys),x[0].shape,flush=True)


if __name__=='__main__':
    for split in sys.argv[2:]:
        cache(Path(sys.argv[1]),split)
