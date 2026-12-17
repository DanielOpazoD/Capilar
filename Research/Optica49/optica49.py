"""Descomposición del cambio de color. Solo recibe la serie RGB alineada."""
import numpy as np
from trazas49 import INNER
from scipy.ndimage import gaussian_filter1d

F = np.float32

def last(a):
    return np.median(a[:,-4:],axis=1,keepdims=True)

def avg(a):
    return np.median(a,axis=2)

def local_mask(rgb,rel,c):
    # Penalización local y reversible. El rojo que excede el fondo temporal
    # del parche O el de sus vecinos se contrasta en cada instante, sin borrar
    # la trayectoria completa. El bloqueo afecta solo a la estimación auxiliar.
    r = rel[:,:,:25,0]
    level = np.percentile(r,15,axis=1,keepdims=True)
    excess = np.maximum(0.,r-level-1.5)
    spatial = np.maximum(0.,r-np.median(r,axis=2,keepdims=True))
    valid = np.all((rgb[:,:,:25,:]>.025)&(rgb[:,:,:25,:]<.97),axis=3)
    w = valid/(1.+(excess/3.5)**2+(spatial/2.)**2)
    count = w.sum(2)
    robust = (w*c[:,:,:25]).sum(2)/np.maximum(.01,count)
    fallback = np.median(c[:,:,:25],axis=2)
    robust = np.where(count>=2.,robust,fallback)
    return np.stack([robust,count/25.,excess.mean(2),excess.max(2),
                     np.std(w,axis=2),robust-fallback],2)

def optical(rgb):
    # Unidades logarítmicas, déficit positivo. Un origen por parche y por canal.
    a = np.log(np.clip(rgb,.025,.98))
    change = 100.*(a-last(a))
    near,far = avg(change[:,:,50:68]),avg(change[:,:,68:86])
    shaft = .5*(near+far)
    ref = shaft[:,:,None,:]
    rel = change[:,:,:50]-ref
    r,g,b = np.moveaxis(rel,-1,0)
    c = .45*g+b-1.45*r
    raw = np.median(c[:,:,:25],axis=2)
    red = r[:,:,:25]
    med = avg(rel[:,:,:25])
    # Dos familias de curvas de transferencia. Una luz aditiva neutra
    # se cancela en G-R y B-R si gamma y el blanco fuesen conocidos.
    anchor = np.exp(last(a[:,:,:25]))
    linear = []
    for gamma in (1.8,2.4):
        delta = 100.*np.expm1(gamma*rel[:,:,:25]/100.)/gamma
        red_g,green_g,blue_g = np.moveaxis(delta,-1,0)
        ratio = (anchor[:,:,:,0,None]/anchor[:,:,:,1:]).clip(.3,4.)**gamma
        diff = .45*(green_g-ratio[:,:,:,0]*red_g)+blue_g-ratio[:,:,:,1]*red_g
        linear.extend([np.median(diff,axis=2),np.std(diff,axis=2)])
    # La trayectoria cromática del cambio común y la pendiente entre
    # zonas permiten separar el barrido de una variación de todo el campo.
    dc = c[:,:,:25]-c[:,:,:25].mean(2,keepdims=True)
    dr = red-red.mean(2,keepdims=True)
    slope = np.mean(dr*dc,axis=2)/(.5+np.mean(dr**2,axis=2))
    light = med[:,:,0]
    red_rate = np.gradient(gaussian_filter1d(light,.85,axis=1),axis=1)
    color_rate = np.gradient(gaussian_filter1d(raw,.85,axis=1),axis=1)
    before = np.minimum.accumulate(light,axis=1)
    after = np.minimum.accumulate(light[:,::-1],axis=1)[:,::-1]
    small = np.median(c[:,:,INNER],axis=2)
    tip = np.median(c[:,:,25:50],axis=2)
    blocks = np.stack([raw,small,tip,light,med[:,:,1],med[:,:,2],*linear,slope,
         np.std(dr,axis=2),np.std(dc,axis=2),np.mean(dr*dc,axis=2),
         red_rate,color_rate,light-before,light-after,light-np.min(light,axis=1,keepdims=True),
         np.mean(np.abs(dc),axis=2),small-raw,tip-raw,
         np.median(r[:,:,25:50],axis=2)-light],axis=2)
    info = np.broadcast_to(np.concatenate([np.median(anchor,axis=2),
             np.median(np.exp(last(a[:,:,50:86])),axis=2)],axis=2),(*raw.shape,6))
    spread = np.percentile(red,[10,90],axis=2).transpose(1,2,0)
    descriptors = np.concatenate([blocks,shaft,near-far,info,spread,local_mask(rgb,rel,c)],2).astype(F)
    assert np.isfinite(descriptors).all()
    return descriptors

def support(rgb,rest):
    # Canal aislado del reposo. Nunca se pasa a optical ni al reloj.
    a = 100.*(np.log(rgb.clip(.025,.985))-np.log(rest[:,None].clip(.025,.985)))
    core,tip,inner = avg(a[:,:,:25]),avg(a[:,:,25:50]),avg(a[:,:,INNER])
    near,far = avg(a[:,:,50:68]),avg(a[:,:,68:86])
    b = np.stack([core,inner,tip,core-near,core-far,inner-near,inner-far,tip-near,tip-far],axis=2)
    rr,gg,bb = np.moveaxis(b,-1,0)
    vals = np.stack([.45*gg+bb-1.45*rr,gg-rr,bb-rr,rr,gg,bb],axis=3)
    early = np.median(vals[:,:2],axis=1)
    late = np.median(vals[:,-5:],axis=1)
    end = np.median(vals[:,-2:],axis=1)
    tail = np.std(vals[:,-6:],axis=1)
    ratio = late/(np.maximum(1.5,early))
    proj = (late[:,:,:3]*early[:,:,:3]).sum(2)/np.maximum(3.,(early[:,:,:3]**2).sum(2))
    g = np.c_[early.reshape(len(b),-1),late.reshape(len(b),-1),end.reshape(len(b),-1),
              tail.reshape(len(b),-1),ratio.reshape(len(b),-1),proj,proj[:,3:].mean(1),
              proj[:,3:].std(1),np.median(late[:,3:,0],axis=1)]
    return g.astype(F)

def batch(data,fn=optical,size=80):
    out = []
    for k in range(0,len(data['rgb']),size):
        i = slice(k,k+size)
        v = fn(data['rgb'][i]) if fn is optical else fn(data['rgb'][i],data['rest'][i])
        out.append(v)
    return np.concatenate(out)
