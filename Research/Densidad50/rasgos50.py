"""Medir las mismas curvas sobre mallas anidadas y tres frecuencias de lectura."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from malla50 import FINE,SIDES
from trazas49 import frame
from optica49 import support
from banco45 import load_track

CADENCE = ('31','91','todos')
MODES = tuple(f'{side}x{side}-{c}' for c in CADENCE for side in SIDES)
TIMES = FINE[::3]

def curves(series,time):
    # Mismo número de variables de reloj para impedir que la resolución cambie
    # también la capacidad del estimador. Todos los cuadros son anteriores al cierre.
    dist = np.abs(time[:,None]-FINE[None,:])
    nearest = np.argmin(dist,axis=0)
    slot = np.argmin(dist,axis=1)
    wt = np.zeros((len(time),91),dtype='f')
    wt[np.arange(len(time)),slot] = 1.
    empty = wt.sum(0)==0
    wt[nearest[empty],np.flatnonzero(empty)] = 1.
    wt /= wt.sum(0,keepdims=True)
    native = (wt.T@series.transpose(1,0,2).reshape(len(time),-1)).reshape(91,5,-1).transpose(1,0,2)
    one = series[:,nearest]
    ix = np.clip(np.arange(0,91,3)[:,None]+[-1,0,1],0,90)
    return np.concatenate([one[:,::3],one[:,ix].mean(2),native[:,ix].mean(2)])

def describe(u):
    out = []
    for j in (0,1,5):
        c = u[:,:,j]
        smooth = gaussian_filter1d(c,.84,axis=1,mode='nearest')
        amp = .7*smooth[:,:1]+.3*smooth[:,1:2]
        y = smooth/np.maximum(1.,amp)
        dy = np.diff(y,axis=1)
        out.extend([y,smooth,amp,c.std(1),np.std(c-smooth,1),np.ptp(dy,axis=1),np.min(dy,axis=1),
               np.max(dy,axis=1),np.abs(dy).sum(1)])
        for level in (.75,.5,.25,.15,.1):
            cross = y<=level
            out.extend([np.where(cross.any(1),np.argmax(cross,axis=1),31),cross.sum(1)])
    # Evolución del rojo, confianza, centro de cambio, desacuerdo de la falange.
    other = u[:,:,[2,3,4,6,7,8,9,10,11,12]]
    out += [other.mean(1),np.std(other,axis=1),np.ptp(other,axis=1),other[:,::4,:4].reshape(len(u),-1)]
    x = np.concatenate([v.reshape(len(u),-1) for v in out],axis=1).astype('f')
    assert np.isfinite(x).all()
    return x

def compute(z,obs):
    time = obs['time']
    c = curves(obs['values'],time)
    feat = describe(c)
    b = frame(z)
    # Referencia de reposo original, común a todos los vetos, separada del reloj.
    rgb,rest = b['rgb'][None],b['rest'][None]
    g = []
    for sign in (0.,1.,-1.):
        alt = rest.copy()
        alt[:,:50,0] += sign/255.
        alt[:,:50,2] -= sign/255.
        g.append(support(rgb,alt.clip(0.,1.))[0])
    return dict(c=c[:,:,:2],x=feat,g=np.stack(g),pixels=obs['pixels'],count=obs['count'],
          width=obs['width'],at=b['at'],onset=b['onset'],has=bool(rest.any()))
