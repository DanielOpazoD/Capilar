"""Observación en coordenadas del pulpejo. Un punto de corte recibe solo su prefijo."""
import numpy as np
from senal52 import EPS

STEPS = 46

def sample(z,at):
    if not z or at is None:
        return None
    m = z['m']
    begin = m['onset']
    span = at-begin
    if not 3.<=span<=10.+EPS or at+EPS<m['at']:
        return None
    t = z['at']-begin
    keep = (t>=.42)&(z['at']<=at+EPS)&(z['support']>=.4)&(z['spread']<1.25)
    stamps = t[keep]
    if len(stamps)<12 or stamps[0]>1.45 or stamps[-1]<span-.62 or np.diff(stamps).max()>1.:
        return None
    rgb = z['rgb'][keep,:86]
    if not np.isfinite(rgb).all():
        return None
    time = np.linspace(.60,span-.14,STEPS)
    # Mediana de los tres cuadros elegibles más próximos de cada parche.
    index = np.argsort(abs(time[:,None]-stamps),axis=1,kind='stable')[:,:3]
    a = np.median(rgb[index],axis=1)
    motion = np.median(z['delta'][keep][index],1)/max(m['radius'],1.)
    extra = np.c_[time,span-time,motion,np.median(z['support'][keep][index],1),
                 np.median(z['spread'][keep][index],1),abs(time-stamps[index[:,0]])]
    return np.rint(a.clip(0.,1.)*65535.).astype('uint16'),extra.astype('f')
