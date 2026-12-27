"""Dinámica del color en el prefijo. Ninguna entrada identifica la mano o el ensayo."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from gradiente54 import X,Y,CENTER
from registro55 import STEPS
from banco55 import ROOT

def middle(x):
    return np.median(x,2)

def lag(x,t):
    """Parte antisimétrica de la correlación para aristas horizontales y verticales."""
    u = x-x.mean(1,keepdims=True)
    u /= np.maximum(.10,u.std(1,keepdims=True))
    u = u.reshape(len(u),STEPS,5,5)
    # Retardos físicos, con redondeo al instante más cercano de cada prefijo.
    delta = (t[:,1]-t[:,0])[:,None]
    out = []
    for axis in (3,2):
        w = np.moveaxis(u,axis,3)
        a,b = w[:,:,:,:-1],w[:,:,:,1:]
        q = np.zeros_like(t)
        for distance in (.30,.60,1.0):
            i = np.arange(STEPS)[None,:]-np.rint(distance/delta).astype(int)
            j = np.arange(len(x))[:,None]
            part = a[j,i.clip(0)]*b-b[j,i.clip(0)]*a
            q += np.where(i>=0,part.mean((2,3)),0.)/3.
        out.append(q)
    return np.stack(out,axis=2)

def spatial(a,l,t):
    color,light = lag(a,t),lag(l,t)
    dot = (color*light).sum(2)
    norm = lambda u: np.sqrt((u*u).sum(2))
    vc,vl = norm(color),norm(light)
    radial = lambda x: middle(x[:,:,CENTER])-middle(x[:,:,~CENTER])
    plane = lambda x: np.stack([x@X.astype('f'),x@Y.astype('f')],2)/50.
    pc,pl = plane(a),plane(l)
    return [radial(a),radial(l),norm(pc),norm(pl),(pc*pl).sum(2),vc,vl,
            dot/((vc+.015)*(vl+.015)),norm(color.cumsum(1)),norm(light.cumsum(1)),
            (color*pc).sum(2),middle(a[:,:,CENTER])]

def encode(rgb,aux):
    t = aux[:,:,0]
    raw = (rgb.astype('f')/65535.).clip(.025,.98)
    q = np.log(raw)*100.
    q -= np.median(q[:,-4:],axis=1,keepdims=True)
    near,far = middle(q[:,:,50:68]),middle(q[:,:,68:86])
    ref = (near+far)*.5
    smooth = lambda x: gaussian_filter1d(x,1.05,axis=1,mode='nearest')
    r,g,b = smooth(q[:,:,:50]-ref[:,:,None]).transpose(3,0,1,2)
    c = b-r+.45*(g-r)
    cm,rm = c[:,:,:25],r[:,:,:25]
    color,red = middle(cm),middle(rm)
    scale = np.maximum(1.5,color[:,:3].mean(1,keepdims=True))
    division = np.maximum(1.5,.70*cm[:,:3].mean(1)+.30*scale)[:,None]
    a = (cm/division).clip(-.6,1.8)
    r0 = rm-red[:,:,None]
    coupling = (r0*(a-middle(a)[:,:,None])).sum(1,keepdims=True)/((r0*r0).sum(1,keepdims=True)+18.)
    clean = a-r0*coupling
    dt = t[:,1:2]-t[:,:1]
    speed = -np.gradient(clean,axis=1)/dt[:,:,None]
    v,l = -np.gradient(color,axis=1)/dt,-np.gradient(red,axis=1)/dt
    # Diferencias en luz aproximadamente lineal. Una fuente aditiva neutra se cancela
    # idealmente antes de las no linealidades de cámara. Conservar ambos caminos.
    linear = (raw[:,:,:25]**2.2)*np.exp(-.022*ref[:,:,None])
    rr,gg,bb = linear.transpose(3,0,1,2)
    h = smooth(bb-rr+.45*(gg-rr))*100.
    h -= np.median(h[:,-4:],1,keepdims=True)
    hc = middle(h)
    linear_scale = np.maximum(1.,hc[:,:3].mean(1,keepdims=True))
    mono = (clean[:,:2].mean(1)-clean[:,-2:].mean(1))/(.04+np.abs(np.diff(clean,axis=1)).sum(1))
    weights = (.12+mono.clip(0.,1.))/(1.+(np.ptp(rm,axis=1)/5.)**2)
    weights /= weights.sum(1,keepdims=True)
    weighted = (clean*weights[:,None]).sum(2)
    channels = [*aux.transpose(2,0,1),color,color/scale,red,middle((b-r)[:,:,:25]),
        middle((g-r)[:,:,:25]),v,v/scale,l,weighted,cm.std(2),rm.std(2),hc,hc/linear_scale,
        -np.gradient(hc,axis=1)/dt/linear_scale,middle(speed),speed.std(2),np.mean(speed>0.,2),
        np.mean(speed<-.05,2),middle(c[:,:,25:]),middle(r[:,:,25:]),*ref.transpose(2,0,1),
        *(near-far).transpose(2,0,1)]
    base = len(channels)
    channels.extend(spatial(clean,rm/5.,t))
    channels.extend(spatial((h/linear_scale[:,:,None]).clip(-.6,1.8),r0/5.,t)[:9])
    out = np.stack(channels,axis=2).astype('f')
    assert np.isfinite(out).all() and base==BASE and out.shape[2]==TOTAL
    return out

BASE,TOTAL = 33,54
if __name__=='__main__':
    import sys,time
    from datos55 import data
    for name in sys.argv[1:]:
        start = time.monotonic()
        a,b,labels = data(name)
        mat = np.concatenate([encode(a[j:j+128],b[j:j+128]) for j in range(0,len(a),128)])
        np.save(ROOT/('campo-'+name+'.npy'),mat)
        print(name,mat.shape,round(time.monotonic()-start,2),flush=True)
