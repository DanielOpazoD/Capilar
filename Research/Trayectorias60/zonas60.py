"""Seguimiento residual por zona y nueva lectura de su color en el prefijo observado."""
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
from huella47 import grid

EPS = 1.e-7
CONFIG = dict(winSize=(11,11),maxLevel=0,criteria=(cv.TERM_CRITERIA_COUNT|cv.TERM_CRITERIA_EPS,12,.015),minEigThreshold=.00001)

def texture(frames):
    # La textura roja reduce el contraste transitorio. El paso alto quita la
    # componente suave. No se compara el nivel absoluto del parche.
    r = frames[...,2].astype('f')
    return np.stack([np.uint8((128.+9.*(a-cv.GaussianBlur(a,(0,0),1.65))).clip(0,255)) for a in r])

def follow(frames,prior,radius,ref):
    """Ancla fija. Cada punto vuelve a su propia referencia, sin sumar deriva."""
    ims = texture(frames)
    target = ims[ref]
    xy = np.ascontiguousarray(prior[ref],dtype='f')
    eig = cv.cornerMinEigenVal(target,11)
    strength = cv.remap(eig,xy[:,0],xy[:,1],cv.INTER_LINEAR).ravel()
    score = np.minimum(1.,strength/.00023)
    offsets = np.zeros_like(prior,dtype='f')
    weights = np.zeros_like(prior[...,0],dtype='f')
    for j,(im,p) in enumerate(zip(ims,prior)):
        q,ok,err = cv.calcOpticalFlowPyrLK(target,im,xy,p.astype('f'),flags=cv.OPTFLOW_USE_INITIAL_FLOW,**CONFIG)
        q = np.where(ok>0,q,p).astype('f')
        back,rev,_ = cv.calcOpticalFlowPyrLK(im,target,q,xy.copy(),flags=cv.OPTFLOW_USE_INITIAL_FLOW,**CONFIG)
        good = (ok*rev).ravel().astype(bool) & np.isfinite(back).all(1) & np.isfinite(q).all(1)
        good &= (q>2.).all(1)&(q<[87.,157.]).all(1)&(xy>2.).all(1)&(xy<[87.,157.]).all(1)
        good &= np.linalg.norm(q-p,axis=1)<min(.25*radius,3.6)
        idx = np.where(good)[0]
        cycle = np.linalg.norm(back[idx]-xy[idx],axis=1)
        quality = score[idx]*np.exp(-.5*(cycle/.55)**2)/(1.+(err[idx,0]/20.)**2)
        offsets[j,idx] = q[idx]-p[idx]
        weights[j,idx] = quality
    # Limitar discrepancias espaciales aisladas sin imponer traslación común.
    dist = np.linalg.norm(xy[:,None]-xy[None],axis=2)
    adj = np.exp(-.5*(dist/max(.27*radius,1.))**2)*(dist>0.)
    other = adj@weights[:,:,None]
    delta = (adj@(weights[:,:,None]*offsets))/np.maximum(other,.001)
    weights /= 1.+np.minimum(1.,other[...,0])*(np.linalg.norm(offsets-delta,axis=2)/1.1)**2
    # No interpolar sobre una zona oculta. Solo atenuar el ruido de las medidas válidas.
    def smooth(x):
        return gaussian_filter1d(x,.8,axis=0,mode='nearest')
    shift = smooth(offsets*weights[...,None])/np.maximum(.001,smooth(weights)[...,None])
    trust = np.clip((weights-.14)/.46,0.,1.)
    shift *= trust[...,None]
    shift[ref] = 0.
    return shift,weights

def color(frames,pos,meta):
    t = np.deg2rad(meta['pose'][2])
    a,b = np.meshgrid(np.linspace(-.10,.10,4),np.linspace(-.10,.10,4))
    d = np.c_[a.ravel(),b.ravel()]@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])
    coords = pos[:,:,None]+meta['radius']*d
    x,y = coords.transpose(3,0,1,2)
    y = y.clip(0,159)+160*np.arange(len(pos))[:,None,None]
    v = cv.remap(frames.reshape(-1,90,3),x.clip(0,89).reshape(len(pos),-1).astype('f'),
                 y.reshape(len(pos),-1).astype('f'),cv.INTER_LINEAR)
    return v.reshape(len(pos),25,16,3).mean(2)[:,:,::-1]/255.

def inputs(t,raw,z,at):
    meta = z['m']
    onset = meta['onset']
    keep = ((z['at']-onset>=.42)&(z['at']<=at+EPS)&(z['support']>=.4)&(z['spread']<1.25))
    stamps = z['at'][keep]
    if len(stamps)<12 or stamps[0]-onset>1.45 or stamps[-1]<at-.62 or np.diff(stamps).max()>1.:
        raise ValueError('Falta continuidad en la trayectoria')
    times = np.linspace(.60,at-onset-.14,46)
    ids = np.argsort(abs(times[:,None]-(stamps-onset)),axis=1,kind='stable')[:,:3]
    # Solo cuadros con sello temporal anterior o igual a esta visita.
    k = np.searchsorted(t,stamps-1.e-5)
    if np.max(abs(t[k]-stamps))>.0001 or max(t[k])>at+EPS:
        raise ValueError('Marcas de tiempo incompatibles')
    prior = grid(meta,np.zeros(2))[None,:25]+z['delta'][keep][:,None]
    if not np.isfinite(prior).all():
        raise ValueError('Geometría incompatible')
    anchor = int(np.argmin(abs(stamps-(at-.5))))
    return raw[k],prior,anchor,ids,times,stamps

def register(t,raw,z,at,detail=False):
    frames,pos,ref,ids,times,stamps = inputs(t,raw,z,at)
    m = z['m']
    from soporte60 import follow as supported
    delta,q = supported(frames,pos,m['radius'],ref)
    def median(v):
        return np.median(v[ids],axis=1)
    # Pares idénticos salvo el desplazamiento de cada zona. Con confianza
    # insuficiente el valor se conserva exactamente en la malla común.
    rgb = z['rgb'][(z['at']-m['onset']>=.42)&(z['at']<=at+EPS)&(z['support']>=.4)&(z['spread']<1.25),:86]
    corrected = np.where((q>.14)[...,None],color(frames,pos+delta,m),rgb[:,:25])
    a = median(rgb)
    local = median(corrected)
    out = dict(t=times.astype('f'),rgb=a,local=local,shift=median(delta),q=median(q))
    if detail:
        j = ids[:,0]
        out.update(stamps=stamps[j],prior=pos[j],observed=pos[j]+delta[j],confidence=q[j],
                   anchor=float(stamps[ref]),triplets=stamps[ids])
    return out
