"""Proyección aditiva y ajuste isotónico ponderado. Diagnóstico óptico, sin fijar un T90."""
import numpy as np
from scipy.optimize import isotonic_regression
from scipy.ndimage import gaussian_filter1d
from campo55 import lag
from persistencia56 import representation

def light(rgb):
    raw = (rgb.astype('f')/65535.).clip(.025,.98)
    ref = .5*(np.median(raw[:,:,50:68],2)+np.median(raw[:,:,68:86],2))
    gain = (ref/np.median(ref,axis=1,keepdims=True)).clip(.55,1.8)
    patch = (raw[:,:,:50]/gain[:,:,None])**2.2
    p = gaussian_filter1d(patch,.85,axis=1,mode='nearest')
    exposure = np.clip((.95-raw[:,:,:50].max(3))/.10,0.,1.)
    # Exceso positivo común en los tres canales. Estimar el tinte a partir de
    # fotogramas con subida y bajada simultáneas, con contracción hacia el blanco.
    high = np.maximum(0.,p-np.partition(p,5,axis=1)[:,5:6])
    mass = np.minimum(high.min(3),.15)*exposure
    h = np.sum(high*mass[:,:,:,None],(1,2))
    unit = ((h+.35)/(h.mean(1,keepdims=True)+.35)).clip(.75,1.25)
    unit = unit/np.linalg.norm(unit,axis=1,keepdims=True)
    u = unit[:,None,None]
    remove = lambda x: x-u*np.sum(u*x,3,keepdims=True)
    anchor = remove((np.median(ref,1)[:,None,None])**2.2)
    scale = np.maximum(.035,np.linalg.norm(anchor,axis=3,keepdims=True))
    axis = anchor/scale
    tissue = remove(p)
    sat = 1.-(tissue*axis).sum(3)/scale[:,:,:,0]
    ang = (tissue*np.cross(axis,u)).sum(3)/scale[:,:,:,0]
    extra = high[:,:,:,0]
    w = exposure/(1.+(extra/.038)**2+(np.gradient(extra,axis=1)/.022)**2)
    return sat,ang,w

def monotone(y,w):
    return np.stack([isotonic_regression(a,weights=b.clip(.0001),increasing=False).x for a,b in zip(y,w)]).astype('f')

def project(rgb,aux):
    sat,ang,w = light(rgb)
    def average(c,k):
        a = w[:,:,k]
        return ((a+.0001)*c[:,:,k]).sum(2)/(a+.0001).sum(2)
    n = w.sum(2)
    mean = average(sat,slice(None))
    fit = monotone(mean,n)
    a,b = [average(sat,slice(j,j+25)) for j in (0,25)]
    anchor = np.median(fit[:,-3:],1,keepdims=True)
    dt = aux[:,1:2,0]-aux[:,:1,0]
    return np.stack([mean,fit-anchor,mean-fit,-np.gradient(fit,axis=1)/dt,
        a-b,average(ang,slice(None)),n/50.,n*n/(w*w).sum(2).clip(.01)/50.,
        sat[:,:,:25].std(2),average(np.abs(sat-mean[:,:,None]),slice(None))],2).astype('f')

def encode(rgb,aux):
    return np.concatenate([representation(rgb,aux),project(rgb,aux)],axis=2)

if __name__=='__main__':
    import sys,time
    from banco56 import ROOT
    from datos55 import data
    from objetivos56 import SETS
    for k in sys.argv[1:] or SETS:
        start = time.monotonic()
        a,b,_ = data(k)
        m = np.concatenate([project(a[i:i+96],b[i:i+96]) for i in range(0,len(a),96)])
        np.save(ROOT/f'proyeccion-{k}.npy',m)
        print(k,m.shape,round(time.monotonic()-start,1),flush=True)
