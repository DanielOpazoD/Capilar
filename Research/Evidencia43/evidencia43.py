"""Lectura de un nivel y localización del primer cruce a partir de evidencia acumulada."""
import numpy as np
from scipy.ndimage import median_filter
from banco43 import AXIS


def crossing(t,d,threshold):
    # Clasificación antes / después del umbral. La duración de una meseta sin
    # nueva información no aporta un cruce. El reloj convierte el índice a segundos.
    signed = np.clip((d-threshold)/(threshold+.015),-1.,1.)
    i = int(np.argmax(np.r_[0.,np.cumsum(signed)]))
    if i<1 or i>=len(d):
        return None
    w = (d[i-1]-threshold)/max(1.e-6,d[i-1]-d[i])
    return float(t[i-1]+np.clip(w,0.,1.)*(t[i]-t[i-1]))


def evidence(levels):
    if levels is None or levels[2:8,0].sum()<4:
        return None
    idx = (levels[:,0]>.5)&(AXIS>=.65-1.e-6)
    if idx.sum()<9:
        return None
    t = AXIS[idx].astype(float)
    d,s,p,e,u = levels[idx,1:].astype(float).T
    if not np.isfinite(levels[idx]).all():
        return None
    m = median_filter(d,size=5,mode='nearest')
    now = float(np.median(d[-5:]))
    prev = (t>=t[-1]-3.2)&(t<=t[-1]-1.5)
    if not prev.any():
        return None
    early = np.median(d[:5])
    avg = float(np.median(p[-5:]))
    late = float(np.quantile(d[-min(9,len(d)):],.75))
    q = {key:crossing(t,m,val) for key,val in [('t90',.10),('t80',.20),('t50',.50),('t85',.15)]}
    first = q['t90']
    if first is not None:
        before,after = t<first,t>=first
        confidence = float(np.median(p[after])-np.median(p[before])) if np.any(after) and np.any(before) else 0.
        support = int(after.sum())
        rebound = float(np.mean(d[after]>.12)) if support else 1.
    else:
        confidence,support,rebound = 0.,0,1.
    return dict(q,d=now,passage=avg,early=float(early),low=float(np.min(m)),late=late,
                absence=float(np.median(e[-5:])),sd=float(np.median(u[-5:])),
                uncertainty=float(np.median(s[-5:])),drop=float(np.median(d[prev])-now),
                change=float(early-now),support=support,conf=confidence,rebound=rebound)


def summarize(seq,retain=False):
    for x in seq:
        if 'levels' in x:
            x['signal'] = evidence(x['levels'])
            if not retain:
                del x['levels']
    return seq


def cached(name):
    from mapas43 import data
    for r,seq in data(name):
        yield r,summarize(seq)
