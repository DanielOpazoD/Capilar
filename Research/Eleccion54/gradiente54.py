"""Gradientes del color relativo y de un canal sensible al brillo en la malla anatómica."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import interp1d

X,Y = [a.ravel() for a in np.meshgrid(np.arange(-2,3),np.arange(-2,3))]
CENTER = (np.abs(X)<=1)&(np.abs(Y)<=1)

def map_at(z,end=9.80):
    if z is None:
        return
    age = z['at']-z['m']['onset']
    mask = (age>=.42)&(age<=end+1.e-7)&(z['support']>=.4)&(z['spread']<1.25)
    stamps = age[mask]
    if len(stamps)<(end-.6)*5 or stamps[0]>.95 or stamps[-1]<end-.28 or np.max(np.diff(stamps))>.65:
        return
    raw = z['rgb'][mask,:86].astype(float)
    if not np.isfinite(raw).all():
        return
    grid = np.arange(.60,end-.145,.10)
    log = np.log(raw.clip(.025,.98))*100.
    log -= np.median(log[-4:],0)
    # Corregir la deriva común con dos conjuntos de referencias independientes.
    near = np.median(log[:,50:68],1)
    far = np.median(log[:,68:86],1)
    q = log[:,:25]-.5*(near+far)[:,None]
    q = np.concatenate([q,near[:,None],far[:,None]],axis=1)
    a = interp1d(stamps,q,axis=0,bounds_error=False,fill_value=(q[0],q[-1]))(grid)
    r,g,b = gaussian_filter1d(a,1.65,axis=0,mode='nearest').transpose(2,0,1)
    c = b-r+.45*(g-r)
    speed = -np.gradient(c,.1,axis=0)
    light = -np.gradient(r,.1,axis=0)
    return grid,c,r,speed,light,-np.gradient(g-r,.1,axis=0),-np.gradient(b-r,.1,axis=0)

def vectors(z):
    data = map_at(z)
    if data is None:
        return
    t,c,r,v,l,dg,db = data
    cm,rm,vm,lm = [np.median(a[:,:25],1) for a in (c,r,v,l)]
    reference = v[:,25:]
    v,l,c,dg,db = (a[:,:25] for a in (v,l,c,dg,db))
    # Todos los brazos usan la misma discretización y el mismo filtro de seguimiento.
    def features(*a):
        x = np.stack(a,axis=1).reshape(13,7,-1)
        return x.mean(1).ravel()
    global_x = features(cm,rm,vm,lm,np.gradient(vm,.1),np.median(dg,1),np.median(db,1),
                       reference[:,0],reference[:,1],np.abs(reference[:,0]-reference[:,1]))
    def mad(a):
        return np.median(abs(a-np.median(a,1,keepdims=True)),1)
    agree = (dg>0.)&(db>0.)&(v>abs(l)*.5)
    # Cada estadístico de este bloque se conserva si se permutan las posiciones juntas.
    local = features(mad(v),mad(c),mad(l),np.mean(agree,1),np.mean(v>0.,1),
                   np.quantile(v,.2,axis=1),np.quantile(v,.8,axis=1),
                   np.mean((v-vm[:,None])*(l-lm[:,None]),1),mad(np.gradient(v,.1,axis=0)))
    def edges(a):
        a = a.reshape(-1,5,5)
        return .5*(np.mean(abs(np.diff(a,axis=1)),(1,2))+np.mean(abs(np.diff(a,axis=2)),(1,2)))
    def shape(a):
        return np.median(a[:,CENTER],1)-np.median(a[:,~CENTER],1)
    # Las coordenadas son índices de la cuadrícula, sin suponer flujo radial.
    spatial = features(shape(c),shape(v),shape(l),edges(v),edges(l),edges(c),v@X/50.,v@Y/50.,
                      l@X/50.,l@Y/50.,np.mean(agree[:,CENTER],1))
    result = np.r_[global_x,local,spatial].astype('f')
    assert np.isfinite(result).all()
    return result

DIMS = (130,247,390)
