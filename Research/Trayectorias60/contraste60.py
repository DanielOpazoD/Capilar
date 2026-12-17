"""Las dos ramas comparten instantes, óptica, soporte y malla de comprobación."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from campo58 import INNER
from huella58 import PROJ

def project(x,w):
    return (x*w).sum(2)/w.sum(2).clip(.01)

def curves(rgb,local,q,shift,t,origin,active,detail=False):
    def smooth(v):
        return gaussian_filter1d(v,.86,axis=1,mode='nearest')
    def centered(v):
        return v-np.median(v[:,-6:],axis=1,keepdims=True)
    def percent(v):
        return v/np.maximum(2.,np.abs(v[:,:3].mean(1,keepdims=True)))
    log = lambda v:100.*np.log(v.clip(.025,.985))
    # Las dos mitades de la falange dan una referencia común e independiente.
    anchor = log(rgb[:,:,50:86])
    reference = .5*(np.median(anchor[:,:,:18],2)+np.median(anchor[:,:,18:],2))
    # La excursión local del rojo respecto de la referencia y del resto de
    # la malla advierte de reflejos. La confianza baja no quita tejido a ciegas.
    red = centered(log(local[...,0])-reference[:,:,None,0])
    flash = abs(red-np.median(red,2,keepdims=True))
    bright = 1./(1.+(flash/6.)**2)
    keep = (q>.14)*bright*(np.max(local,3)<.985) if active else np.zeros_like(q)
    patched = rgb[:,:,:25]+keep[...,None]*(local-rgb[:,:,:25])
    weight = (1.+.9*q)*(.35+.65*bright) if active else np.ones_like(q)
    shape = origin[:,None].astype('f')
    weight *= (.10+shape)
    a = log(patched)-reference[:,:,None]
    b = log(rgb[:,:,25:50])-reference[:,:,None]
    def axis(v):
        return v[...,2]+.45*v[...,1]-1.45*v[...,0]
    c,g,r = map(smooth,(axis(a),a[...,1]-a[...,0],a[...,0]))
    test = smooth(axis(b))
    d = centered(c)
    ro = centered(r)
    # Dos lecturas de la misma zona. Un desplazamiento brillante no
    # debe determinar la amplitud o el final de la recuperación.
    slope = (np.sum((d@PROJ)*(ro@PROJ),2)/(36.+np.sum((ro@PROJ)**2,2))).clip(-2.,2.)
    clean = d-slope[:,:,None]*(ro-np.median(ro,2,keepdims=True))
    signal = project(clean,weight)
    support = (keep>.5).mean((1,2)) if active else np.zeros(len(t))
    residual = np.linalg.norm(shift,axis=-1)
    confidence = (q>.60).mean((1,2)) if active else np.zeros(len(t))
    gate = np.c_[support,confidence,(flash>6.).mean((1,2)),residual.mean((1,2)),q.mean((1,2))]
    init = clean[:,:4].mean(1,keepdims=True)
    def weighted(y):
        return project(y,weight)
    def subset(y,mask):
        return project(y[:,:,mask],weight[:,:,mask])
    zone = project(init*clean,weight)/(4.+project(init**2,weight))
    seq = [t,t[:,-1:]-t,signal,percent(signal),weighted(d),weighted(ro),weighted(centered(g)),
           np.median(d,2),np.median(centered(test),2),subset(clean,INNER),subset(clean,~INNER),
           clean.std(2),ro.std(2),zone,weighted(c),weighted(r),np.median(c,2)-np.median(test,2),
           centered(reference[...,0]),centered(axis(reference)),slope,
           np.gradient(signal,axis=1),np.gradient(zone,axis=1),
           weighted(q) if active else np.zeros_like(t),weighted(residual) if active else np.zeros_like(t)]
    out = np.stack(seq,2).astype('f')
    if detail:
        return out,gate,dict(clean=clean,keep=keep,weight=weight,flash=flash,patched=patched)
    return out,gate

def features(seq,c):
    t = seq[:,:,0]
    times = c[:,0]
    # Evaluar el cambio a ambos lados de la predicción, siempre dentro de la visita.
    ix = np.rint((times-t[:,0])/(t[:,1]-t[:,0])).astype(int)
    take = (ix[:,None]+np.array([-5,-2,0,2,5])[None]).clip(0,45)
    local = seq[np.arange(len(seq))[:,None],take][:,:,[2,3,5,8,9,10,13,16,19,20,21,22,23]]
    v = seq[:,:,[2,3,5,8,9,10,13,16,19,20,21,22,23]]
    return np.c_[v[:,:3].mean(1),v[:,-6:].std(1),np.ptp(v,1),v.mean(1),
                 local.reshape(len(v),-1),(local[:,1]-local[:,3]),np.gradient(v,axis=1).std(1)].astype('f')
