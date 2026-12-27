"""Ajuste causal de formas con intercepto y escala libres por canal. Sin reposo."""
from functools import lru_cache
import numpy as np
from optica46 import contrasts

GRID = np.linspace(.135,.99,32)
AGES = np.exp(np.linspace(np.log(.26),np.log(2.9),72))
FAMILIES = np.array([.68,.81,.95,1.,1.15,1.32,1.55,1.78,2.05])
@lru_cache(None)
def templates():
    a = GRID[None,None,:]/AGES[:,None,None]
    rising = 10.**(-a**FAMILIES[None,:,None])
    biphasic = .65*np.exp(-5*a)+.35*np.exp(-1.3*a)
    rational = (1.+(10.**.4-1.)*a**FAMILIES[None,::2,None])**(-2.5)
    d = np.concatenate([rising,biphasic,rational],axis=1)
    # La base y la escala de cada proyección se eliminan por mínimos cuadrados.
    def basis(y):
        y = y-y.mean(-1,keepdims=True)
        return y/np.linalg.norm(y,axis=-1,keepdims=True).clip(1.e-7)
    return np.stack([basis(d),basis(d.clip(.1))]).astype('f')

def trace(s):
    # Tres referencias independientes de cámara y dos grupos de tejido.
    p = contrasts(s['p'])
    a = p[:,:,[1,2]]
    return np.column_stack([a[:,i] for i in (0,1,2,3,4,5)])

def curve_prefix(s,tick,photons):
    m = s['m']
    if tick<m['at'] or tick-m['onset']<5.5:
        return
    n = np.searchsorted(s['at'],tick+1.e-7,'right')
    t = s['t'][:n]
    age = tick-m['onset']
    if len(t)<30 or t[-1]<age-.25:
        return
    use = (t/age>.08)&(t>=.48)
    t = t[use]
    if len(t)<24 or np.diff(t).max()>.86:
        return
    w = np.maximum(0.,1.-np.abs(t[None,:]-age*GRID[:,None])/max(.40,age*.047))
    if np.min(w.sum(1))<.75:
        return
    x = (w/w.sum(1,keepdims=True))@photons[:n][use]
    amp = x[:2].mean(0)-x[-2:].mean(0)
    if np.median(amp)<.028 or (amp>.03).sum()<5:
        return
    a = x-x.mean(0)
    scale = np.linalg.norm(a,axis=0)
    norm = a/np.maximum(scale,.045)
    # Suprimir los canales que se mueven en sentido contrario o entre dientes.
    rough = np.linalg.norm(np.diff(norm,n=2,axis=0),axis=0)
    quality = np.clip((amp-.01)/.08,0.,1.)/(.12+rough)
    mean = norm@quality/quality.sum().clip(1.e-6)
    mean /= max(.1,np.linalg.norm(mean))
    scatter = (norm-mean[:,None]).std(1)
    last = (x-x[-2:].mean(0))/np.maximum(amp,.035)
    early = np.median(last,1)
    # Forma del tramo final, incluyendo una pausa o nueva aceleración.
    lastgrid = age-np.linspace(min(.65*age,8.),.12,20)
    wp = np.maximum(0.,1.-np.abs(t[None,:]-lastgrid[:,None])/.42)
    if wp.sum(1).min()<.5:
        return
    tail = (wp/wp.sum(1,keepdims=True))@photons[:n][use]
    tail = (tail-tail[-2:].mean(0))/np.maximum(amp,.035)
    return mean,np.r_[np.median(amp),np.std(amp),np.median(rough),scatter.mean(),
                       np.median(amp[2:4]),np.median(amp[4:8]),age,early,
                       np.diff(early),np.median(tail,1),np.diff(np.median(tail,1)),
                       np.median(tail[:,2:4],1),np.median(tail[:,4:8],1)]

def project(means):
    # Usar una dimensión de reducción fija. Añadir el futuro al video no debe
    # modificar el resultado del ajuste en un prefijo ya recibido.
    basis = templates()
    corr = np.einsum('tfad,nd->ntfa',basis,np.asarray(means,dtype='f'),optimize=False)
    idx = corr.max(3).argmax(2)
    z = AGES[idx]
    strength = corr.max(axis=(2,3))
    broad = np.exp((corr.max(3)-strength[:,:,None])/.0014)
    broad /= broad.sum(2,keepdims=True)
    center = broad@AGES
    width = np.sqrt(np.sum(broad*(AGES-center[:,:,None])**2,2))
    return np.column_stack([z,center,width,strength,strength[:,1]-strength[:,0]])

def paths(s,ticks):
    if s is None:
        return {}
    photons = trace(s)
    ticks = list(ticks)
    u = [(at,q) for at in ticks if (q:=curve_prefix(s,at,photons)) is not None]
    if not u:
        return {}
    fits = project([x[0] for _,x in u])
    return {k:np.r_[a,b].astype('f') for (k,(_,b)),a in zip(u,fits,strict=True)}
