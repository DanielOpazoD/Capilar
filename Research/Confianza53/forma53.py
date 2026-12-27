"""Ajustes con amplitud y asíntota libres. Un buen ajuste es una hipótesis, nunca prueba de cruce."""
from functools import lru_cache
import numpy as np
from scipy.ndimage import gaussian_filter1d

@lru_cache(None)
def library(length):
    # Fracción de tiempo visible. Se recorre una familia monótona y otra que detiene el reloj.
    t = np.linspace(.60,length-.14,46)[None]
    t90,shape = [a.ravel()[:,None] for a in np.meshgrid(np.arange(.9,11.6,.15),[.68,.85,1.,1.18,1.45,1.75,2.,2.4])]
    plain = (t/t90)**shape
    u,k,part,w = [a.ravel()[:,None] for a in np.meshgrid(np.arange(1.15,8.8,.30),
             [.8,1.,1.25,1.55,1.95],[.60,.74,.86,.97],np.arange(.6,4.65,.45))]
    stop = u*part
    visible = ((stop+w)<length-.20).ravel()
    u,k,stop,w = [x[visible] for x in (u,k,stop,w)]
    late = ((t-np.clip(t-stop,0.,w))/u)**k
    models = []
    for power,meta in ((plain,np.c_[t90,shape,np.zeros_like(t90),np.zeros_like(t90)]),
                       (late,np.c_[u+w,k,stop,w])):
        raw = 10.**(-power)
        m = raw.mean(1,keepdims=True)
        norm = np.linalg.norm(raw-m,axis=1,keepdims=True).clip(1.e-6)
        models.append((((raw-m)/norm).T.copy(),meta,m[:,0],norm[:,0]))
    return models

def profiles(batch):
    s = gaussian_filter1d(batch['dense'].astype(float),1.48,axis=1,mode='nearest')[:,::2]
    span = batch['at']-batch['onset']
    labels = np.maximum(3.5,np.rint(span*2.)/2)
    c = .50*s[:,:,0]+.28*s[:,:,1]+.22*s[:,:,8]
    # Dos contrastes de canal como testigos y un control acromático.
    rgb = s[:,:,[2,3,4,7,8]]
    x = c-c.mean(1,keepdims=True)
    field = rgb-rgb.mean(1,keepdims=True)
    out = []
    for length in np.unique(labels):
        ids = np.flatnonzero(labels==length)
        a = x[ids]
        total = (a*a).sum(1)
        denom = total.clip(1.e-6)
        f = []
        for curves,meta,mean,norm in library(float(length)):
            fit = (a@curves).clip(0.)
            j = fit.argmax(1)
            best = fit[np.arange(len(ids)),j]
            err = np.sqrt((total-best**2).clip(0.)/a.shape[1])
            gain = best/norm[j]
            level = c[ids].mean(1)-gain*mean[j]
            shape = curves[:,j].T
            residual = a-best[:,None]*shape
            projected = np.einsum('btk,bt->bk',field[ids],shape)
            fc = projected/np.linalg.norm(field[ids],axis=1).clip(.001)
            f.append(np.c_[meta[j],err,1.-best**2/denom,gain,level,level/(.1+gain),
                     np.std(residual[:,-9:],1),residual[:,-4:].mean(1),fc,projected[:,2]/(1.+best),
                     np.max(np.abs(residual),1)])
        A,B = f
        cols = np.c_[A,B,B[:,4]-A[:,4],B[:,5]-A[:,5],B[:,0]-A[:,0],
                 (A[:,4]-B[:,4])/(.05+A[:,4]),B[:,2]+B[:,3]-span[ids]]
        out.append((ids,cols))
    features = np.empty((len(x),out[0][1].shape[1]))
    for ids,v in out:
        features[ids] = v
    # El tiempo de la biblioteca se corrige por la duración efectiva de este prefijo.
    scale = (span-.74)/(labels-.74)
    times = .60+(features[:,[0,18]]-.60)*scale[:,None]
    return features,times
