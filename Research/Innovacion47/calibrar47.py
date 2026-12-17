"""Contrastar pronósticos ópticos contra predictores de igual antigüedad."""
import numpy as np
import torch
from hashlib import sha256
from functools import lru_cache
from banco47 import ROOT,HERE,save
from senal47 import LAGS,TICKS
from ciclo47 import models,batch
FILE = ROOT/'escalas.npz'

def mask(issued,n):
    # La recta, el reloj y la red se enfrentan a los mismos puntos.
    a = np.arange(4,len(TICKS)-n)
    return a[issued[a]&issued[a-4]&issued[a+n]]

def fit():
    torch.set_num_threads(1)
    with np.load(ROOT/'curso.npz',allow_pickle=False) as f:
        ids = np.flatnonzero(f['g']%11==0)
        q = {k:f[k][ids] for k in ('x','y','issued','guard','labels','g')}
    packs = [batch({k:v[i:i+40] for k,v in q.items()},models()) for i in range(0,len(ids),40)]
    p = {k:np.concatenate([b[k] for b in packs]) for k in ('delta','scale')}
    curves = []
    for j,n in enumerate(LAGS):
        z = []
        for i,y in enumerate(q['y']):
            t = mask(q['issued'][i],n)
            if not t.size:
                continue
            z.append(np.column_stack((q['labels'][i,t,6],y[t+n]-y[t],p['delta'][i,t,j],
                         p['scale'][i,t,j],n*(y[t]-y[t-4])/4.)))
        o = np.vstack(z)
        est = []
        for k in range(37):
            sel = abs(o[:,0]-k)<1.6
            if sel.sum()<60:
                sel = np.argsort(abs(o[:,0]-k))[:60]
            future = o[sel,1:5]
            center = np.median(future,0)
            est.append(np.r_[center,np.mean(abs(future-center),0),np.mean(abs(future),0),
                        np.mean(abs(future-o[sel,13:17]),0)])
        factor = np.quantile(abs(o[:,1:5]-o[:,5:9])/o[:,9:13],.9,axis=0)/np.log(10.)
        curves.append(np.column_stack([est,np.broadcast_to(factor,(37,4))]))
    np.savez(FILE,lut=curves)
    print(len(set(q['g'])),len(ids),sha256(FILE.read_bytes()).hexdigest(),flush=True)

@lru_cache(None)
def calibration():
    if sha256(FILE.read_bytes()).hexdigest()!=(HERE/'escalas.sha256').read_text().split()[0]:
        raise ValueError('Escalas no selladas')
    with np.load(FILE,allow_pickle=False) as f:
        return f['lut']

def crps(d,b):
    # Puntuación de probabilidad ordenada continua de una distribución de Laplace.
    scale = b.clip(.01)
    return abs(d)+scale*np.exp(-abs(d)/scale)-.75*scale

def metrics(s,p):
    out = {}
    if not s:
        return out
    y = s['y']
    for j,n in enumerate(LAGS):
        t = mask(s['issued'],n)
        if not len(t):
            continue
        ages = np.rint(TICKS[t]-s['m']['onset']).clip(0,36).astype(int)
        center,clock,flat,line,temp = np.split(calibration()[j,ages],5,axis=1)
        diff = y[t+n]-y[t]
        res = (diff,diff-n*(y[t]-y[t-4])/4.,diff-center,diff-p['delta'][t,j])
        b = p['scale'][t,j]*temp
        scores = [float(crps(r,v).mean()) for r,v in zip(res,(flat,line,clock,b),strict=True)]
        out[str(n//2)] = dict(n=int(len(t)),mae=[float(abs(a).mean()) for a in res],crps=scores,
             coverage=float((abs(res[-1])<=b*np.log(10.)).mean()),width=float((2*b*np.log(10.)).mean()))
    return out

if __name__=='__main__':
    fit()
