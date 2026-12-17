"""Reloj sobre la curva reconstruida. La autorización se calcula en un canal aparte."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from trazas49 import TIMES
from luz49 import restore,network

DEPTH = 18

def summarize(raw,signal,q):
    # Los cruces internos son descriptores auxiliares del tramo visible.
    # El reloj se aprende contra el T90 completo y no se cierra por el último bloque.
    s = gaussian_filter1d(signal,.87,axis=1,mode='nearest')
    amp = .65*s[:,0]+.35*s[:,1]
    a = s/np.maximum(amp[:,None],2.)
    slope = -np.diff(a,axis=1)/.3
    late = a[:,-6:]
    features = [amp,s.max(1),s.min(1),a.mean(1),a[:,:9].mean(1),
           slope.max(1),slope.min(1),np.median(slope[:,2:10],axis=1),np.std(late,axis=1),
           slope[:,-6:].mean(1),np.sum(np.abs(slope),axis=1),np.std(signal-s,axis=1)]
    for level in (.85,.70,.5,.35,.20,.1):
        below = a<level
        j = np.argmax(below,axis=1)
        j[~below.any(1)] = len(TIMES)-1
        j = np.clip(j,1,len(TIMES)-1)
        i = np.arange(len(a))
        v = a[i,j-1]
        t = TIMES[j-1]+.3*np.clip((v-level)/np.maximum(.01,v-a[i,j]),0.,1.)
        features.extend([t,(a>level).sum(1)])
    r = raw[:,:,3]
    ref = raw[:,:,23:29]
    nuisance = np.c_[np.ptp(r,axis=1),np.std(r,axis=1),
         np.median(raw[:,:,11:13],axis=1),np.ptp(ref,axis=1),
         raw[:,:,38].mean(1),q]
    x = np.c_[np.stack(features,axis=1),a,s,np.diff(s,axis=1),nuisance]
    return x.astype('f')

def channels(d,net,p,correct=True):
    raw = d['x']
    light = raw[:,:,0]
    signal = restore(raw,net,p) if correct else light-np.median(light[:,-4:],axis=1,keepdims=True)
    return summarize(raw,signal,d['q']),signal

def forest(x,m,name):
    f,c,l,r,v,root = (m[name+k] for k in 'fclrvz')
    pos = np.broadcast_to(root,(len(x),len(root)))
    rows = np.arange(len(x))[:,None]
    x = x.astype('f')
    for _ in range(DEPTH):
        pos = np.where(x[rows,f[pos]]<=c[pos],l[pos],r[pos])
    return v[pos]

def clock(x,g,m):
    # La hora y la dispersión jamás se calculan con el color de reposo.
    t = forest(x,m,'t')
    score = forest(np.c_[x,g],m,'p').mean(1)
    return np.median(t,axis=1),np.std(t,axis=1),score
