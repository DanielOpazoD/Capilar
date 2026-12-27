"""Modelo de caída con asíntota libre y comprobación separada del color de reposo."""
from math import isfinite
import numpy as np
from scipy.ndimage import median_filter
from representacion40 import AXIS,CORE

TIMES = np.arange(.5,32.01,.20)
SHAPES = np.array([.62,.76,.9,1.,1.15,1.32,1.52,1.72,1.95])
DURATION = np.repeat(TIMES,len(SHAPES))
SHAPE = np.tile(SHAPES,len(TIMES))
GRID = 10.**(-(AXIS[None].astype(float)/DURATION[:,None])**SHAPE[:,None])


def fit(t,valid,y):
    # Perfilar toda la familia. La constante y la amplitud son libres para cada pareja.
    v = valid & (AXIS.astype(float)>=.65-1.e-6)
    data = y[t>=.65-1.e-6]
    if len(data)<8:
        return {}
    models = GRID[:,v]
    a = models-models.mean(1,keepdims=True)
    norm = (a*a).sum(1).clip(.00001)
    trace = median_filter(data,size=3,mode='nearest')
    centered = trace-trace.mean()
    weights = np.maximum(0.,(a@centered)/norm)
    error = np.maximum(0.,centered@centered-weights**2*norm)/len(trace)
    idx = int(np.argmin(error))
    floor = float(trace.mean()-weights[idx]*models[idx].mean())
    size = max(.04,float(weights[idx]))
    resid = np.sqrt(error[idx])/size
    ok = (error<=error[idx]+max(.0025**2,.10*error[idx])) & (weights>.025)
    candidates = DURATION[ok]
    return dict(fit=float(DURATION[idx]),shape=float(SHAPE[idx]),resid=float(resid),
                wide=float(np.ptp(candidates)) if len(candidates) else 35.,
                limit=floor,amplitude=float(weights[idx]),
                tail=float((np.median(data[-5:])-floor)/size))


def photometry(x):
    valid = x[:,-1]>.5
    t = AXIS[valid].astype(float)
    if len(t)<10 or (t<1.7).sum()<3:
        return None
    rgb = np.log(x[valid,:261].reshape(len(t),87,3).clip(.025,.99))
    chroma = rgb[:,:,1:]-rgb[:,:,:1]
    mid = np.median(chroma[:,CORE],1)
    all25 = np.median(chroma[:,:25],1)
    tip = np.median(chroma[:,25:50],1)
    shaft = np.median(chroma[:,50:68],1)
    # Compensar solo el cambio común a través de la falange. Limitar los cambios
    # de la referencia cuando la falange también se mueve o refleja luz.
    shade = .68*(shaft-np.median(shaft,0)).clip(-.06,.06)
    zones = np.stack((mid,all25,tip),1)-shade[:,None]
    main = np.median(zones[:,:,0],1)
    early = (t>=.5)&(t<1.7)
    if early.sum()<3:
        return None
    delta = np.median(zones[early],0)-np.median(zones[-6:],0)
    amp = max(.03,float(np.median(delta[:,0])))
    # Pendiente y diferencia local en ventanas fijas de tiempo real.
    tail = t>=t[-1]-2.4
    u = t[tail]-np.mean(t[tail])
    slopes = -(u@zones[tail,:,0])/max(.01,float(u@u))/amp
    prior = (t>=t[-1]-2.5)&(t<=t[-1]-1.5)
    if not prior.any():
        return None
    drop = (np.median(zones[prior,:,0],0)-np.median(zones[-4:,:,0],0))/amp
    late = zones[tail,:,0]
    quality = dict(exc=float(np.median(delta[:,0])),core=float(delta[0,0]),blue=float(np.median(delta[:,1])),
                   delta=float(np.ptp(delta[:,0])),rate=float(np.median(slopes)),swing=float(np.ptp(slopes)),
                   change=float(np.median(drop)),noise=float(np.median(abs(np.diff(late,axis=0)))/amp),
                   support=float(valid[:np.flatnonzero(valid)[-1]+1].mean()),end=float(t[-1]))
    quality.update(fit(t,valid,main))
    if 'fit' not in quality or not all(isfinite(v) for v in quality.values()):
        return None
    return quality


def check_rest(x,meta,rest):
    # Comprobar la compatibilidad en varias regiones, sin calcular el umbral de T90.
    if rest is None or meta['onset']<1.8:
        return None
    a = x[x[:,-1]>.5]
    if len(a)<10:
        return None
    r = float(meta['radius_px'])
    cx,cy = meta['contact']
    yy,xx = np.mgrid[:160,:90]
    rr = np.square(xx-cx)+np.square(yy-cy)
    prior = np.log(rest.clip(.025,.99))
    after = np.log(a[-6:,:75].reshape(-1,25,3).clip(.025,.99))
    gaps = []
    for ids,width in ((CORE,.40),(range(25),.63)):
        mask = rr<(width*r)**2
        if mask.sum()<8:
            return None
        pre = np.median(prior[mask,1]-prior[mask,0])
        current = np.median(after[:,ids,1]-after[:,ids,0])
        gaps.append(float(current-pre))
    return float(np.mean(gaps))
