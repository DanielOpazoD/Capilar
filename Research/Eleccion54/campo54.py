"""Contrastes del pulpejo en dos mallas de 25 parches y referencia sobre la falange."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from senal52 import EPS

def zones(z,at):
    # Extraer únicamente cuadros de este corte, sin imagen previa a la presión.
    onset = z['m']['onset']
    time = z['at']-onset
    keep = (z['at']<=at+EPS)&(time>=.42)&(z['support']>=.4)&(z['spread']<1.25)
    stamps = time[keep]
    rgb = z['rgb'][keep,:86]
    if len(stamps)<10 or not np.isfinite(rgb).all():
        return np.zeros((46,40),dtype='f')
    target = np.linspace(.60,at-onset-.14,46)
    order = np.argsort(abs(target[:,None]-stamps),axis=1,kind='stable')[:,:3]
    a = np.median(rgb[order],axis=1)
    q = np.log(a.astype(float).clip(.025,.98))*100.
    q -= np.median(q[-4:],axis=0)
    near,far = np.median(q[:,50:68],axis=1),np.median(q[:,68:86],axis=1)
    ref = .5*(near+far)
    value = q[:,:50]-ref[:,None]
    r,g,b = value.transpose(2,0,1)
    c = b-r+.45*(g-r)
    cm = c[:,:25]
    offsets = np.array([6,7,8,11,12,13,16,17,18])
    center = cm[:,offsets]
    rim = np.delete(cm,offsets,axis=1)
    color = np.median(cm,axis=1)
    scale = max(1.,color[:3].mean())
    # Parches con excursión acromática pequeña y centro desaturado.
    noise = np.median(abs(np.diff(cm,axis=0)),axis=0)
    gloss = np.ptp(r[:,:25],axis=0)
    w = 1./((.4+noise)*(1.+(gloss/6.)**2))
    w /= w.sum()
    u,v = np.meshgrid(np.linspace(-1.,1.,5),np.linspace(-1.,1.,5))
    center_l,edge_l = np.median(center,1),np.median(rim,1)
    k = np.stack([np.median(cm[:,idx],1) for idx in [u.ravel()>0,u.ravel()<0,v.ravel()>0,v.ravel()<0]],1)
    motion = np.median(z['delta'][keep][order],1)
    wave = gaussian_filter1d(np.stack([color,center_l,edge_l,np.median(c[:,25:],1)],1),.9,axis=0)
    result = np.c_[target,at-onset-target,color,color/scale,cm@w,center_l,edge_l,(center_l-edge_l)/scale,
        np.median(c[:,25:],axis=1),np.std(cm,1),np.std(r[:,:25],1),np.median(r[:,:25],1),
        np.median(g[:,:25]-r[:,:25],1),np.median(b[:,:25]-r[:,:25],1),
        k/scale,np.ptp(k,1),ref,near-far,np.gradient(wave,axis=0)/scale,motion,
        np.std(c[:,25:],1),np.median(r[:,25:],1),np.median(z['support'][keep][order],1),
        np.median(z['spread'][keep][order],1),np.ptp(r[:,:25],1),np.median(r[:,offsets],1),
        np.std(center,1),np.std(rim,1),np.abs(target-stamps[order[:,0]])]
    assert result.shape==(46,40),result.shape
    return result.astype('f')
