"""Datos exclusivamente observables en un prefijo ya cerrado. El reposo solo puede vetar."""
import numpy as np
from inferir36 import score
from inferir37 import stability
from inferir38 import clocks
from prefijos39 import AXIS


def optical(x,meta,rest):
    # Contrastes del núcleo y su periferia, en la zona de contacto y la punta.
    valid = x[:,-1]>.5
    t = AXIS[valid]
    rgb = np.log(x[valid,:261].reshape(len(t),87,3).clip(.02,.99))
    z = rgb[:,:,1:]-rgb[:,:,:1]
    core = [6,7,8,11,12,13,16,17,18]
    center = np.median(z[:,core],1)
    ring = np.median(z[:,:25],1)
    whole = np.median(z[:,25:50],1)
    reference = np.median(z[:,50:68],1)
    # Perfil relativo al primer color visible y a la cola observada en este instante.
    # No se sustituye la meseta por un color previo a la presión.
    series = np.stack([center[:,0],center[:,1],ring[:,0],whole[:,0],
                       center[:,0]-reference[:,0],ring[:,1]-reference[:,1]],1)
    early = np.median(series[(t>=.5)&(t<1.7)],0)
    recent = np.median(series[-5:],0)
    span = early-recent
    pos = np.maximum(span,.035)
    relative = (series-recent)/pos
    smoothed = np.stack([np.median(relative[max(0,j-1):j+2],0)
                         for j in np.rint(np.linspace(0,len(t)-1,11)).astype(int)])
    tails = t>=t[-1]-min(3.,.30*t[-1])
    dt = t[tails].astype(float)
    dt -= dt.mean()
    slopes = -(dt@relative[tails])/max(.01,float(dt@dt))
    info = dict(exc=float(span[0]),regional=float(span[2]),contact2=float(span[3]),
                decay=float(slopes[0]),change=float(np.median(slopes)),
                jitter=float(np.median(abs(relative[-5:,:4]))),
                optical_spread=float(np.std(span[:4])),
                gap_spatial=float(np.median(abs(relative[:,:1]-relative[:,2:4]))),
                evidence=float((span[:4]>.045).sum()),support=float(np.mean(valid[:np.flatnonzero(valid)[-1]+1])))
    for j,seq in enumerate(smoothed[1:-1]):
        info['shape'+str(j)] = float(np.median(seq[:4]))
        info['ref'+str(j)] = float(np.mean(seq[4:]))
    pre = stability(x[:106],meta,rest)
    # La comprobación de 37 tenía un tope de 21,25 s. Comparar con la cola actual.
    pre['gap'] = pre['gap']+float(recent[0]-np.median(center[t<=21.251,0][-6:]))
    pre['excursion'] = info['exc']
    info['rest_gap'] = pre['gap'] if pre['agreement'] else 1.
    info['rest_ratio'] = info['rest_gap']/max(.025,info['exc'])
    return info


def batch(items):
    if not items:
        return []
    x = np.stack([v[1] for v in items])
    summary = score(x[:,:106])
    estimates = clocks(x)
    out = []
    for i,(meta,grid,rest) in enumerate(items):
        q = {k:float(v[i]) for k,v in summary.items()}
        row = dict(q,**optical(grid,meta,rest))
        row.update(estimates[i])
        if not all(np.isfinite(v) for v in row.values()):
            raise ValueError('Señal no finita')
        out.append(row)
    return out
