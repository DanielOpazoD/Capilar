"""Cuánta evidencia espacial sobrevive si se retiran zonas brillantes o discrepantes."""
import numpy as np
from tejido48 import EPS,HALVES,RINGS,U,V,field,time_features,vector,channels

# Una única segunda oportunidad. El primer muestreo a partir de 9,8 s puede
# llegar un cuadro después. No se espera al fin del archivo.
LIMIT = 9.8

def checkpoint(z):
    if not z:
        return
    m = z['m']
    a = z['at']-m['onset']
    ids = np.flatnonzero((a>=LIMIT-EPS)&(a<=10.+EPS))
    if len(ids) and m['at']<=z['at'][ids[0]]+EPS:
        return float(z['at'][ids[0]])

def evidence(z,v):
    k = np.concatenate(v['rows'])
    t = v['t']
    rgb = z['rgb'][k,:25].astype(float)
    clipped = np.mean(np.any((rgb<.026)|(rgb>.97),axis=-1),axis=0)
    # Proxy de cambio acromático. Un parche con reflejo que cambia, recorte
    # o color inestable pierde peso. No se supone calibración de la cámara.
    a = v['x']
    b = v['light']
    high = np.ptp(b,axis=0)
    noise = np.median(abs(np.diff(channels(rgb)[:,:,0],axis=0)),axis=0)
    w = (1.-clipped)**2/(1.+(high/14.)**2)/(1.+(noise/2.)**2)
    reliable = (clipped<.05)&(w>=.16)
    w *= np.clip(a[-2:].mean(0)/5.,0.,1.)
    w /= max(.001,w.sum())
    # Dejar fuera sucesivamente cada mitad y el núcleo. Los relojes resultantes
    # describen sensibilidad, no son réplicas independientes.
    cuts = [np.ones(25,bool)]+[~s for s in HALVES+RINGS]
    weights = np.array([w*s for s in cuts])
    aggregate = a@weights.T/np.maximum(.001,weights.sum(1))
    desc,s = time_features(t,aggregate)
    phase = s[:,[2,4,6]]-s[:,[1,3,5]]
    # Proyección de la trayectoria sobre una única forma espacial y residuo.
    shape = np.maximum(0.,a[-2:].mean(0))
    amp = (a@(shape*w))/max(1.,(shape**2)@w)
    residual = a-np.outer(amp,shape)
    rms = np.sqrt((residual**2)@w)
    # La deformación g deja un residuo negativo en el lado lento. Medimos
    # la dirección en ejes de contacto, incluidos centro y periferia.
    axes = np.stack([U,V,np.hypot(U,V)],1)
    axes -= w@axes
    direction = -(residual*w)@axes
    at = np.arange(1.,8.5,.5)
    gradient = np.r_[phase.mean(0),v['phase'].mean(0),direction.mean(0),
                     np.percentile(direction,75,axis=0)+np.percentile(direction,25,axis=0),
                     (v['parts'][1::2,:4]-v['parts'][::2,:4]).T.ravel(),
                     np.array([np.interp(at,t,h) for h in np.c_[phase,direction,v['phase']].T]).ravel()]
    age = z['at'][k]-z['m']['onset']
    summary = np.r_[age[0],np.diff(age).max(),len(k),reliable.sum(),1./max(w@w,.04),
               np.ptp(desc[:,3]),np.median(desc[:,3]),rms.max(),rms.mean(),np.mean(clipped)]
    extra = np.r_[summary,np.median(desc,0),np.ptp(desc,0),
              np.interp(at,t,amp),np.interp(at,t,rms),np.interp(at,t,s[:,0])]
    return dict(observed=summary,detail=extra,orientation=gradient,visible=reliable,
                distributed=aggregate[:,0],residual=rms)

def describe(z):
    end = checkpoint(z)
    if end is None:
        return
    v = field(z,end)
    if v:
        e = evidence(z,v)
        return dict(**vector(v),**{k:e[k] for k in ('observed','detail','orientation')},at=end)
