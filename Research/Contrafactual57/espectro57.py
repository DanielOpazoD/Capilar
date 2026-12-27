"""Señal óptica por parche. Solo usa las imágenes de un prefijo, sin toma de referencia."""
import numpy as np
from scipy.ndimage import gaussian_filter1d

def centered(x):
    return x-np.median(x[:,-4:],axis=1,keepdims=True)

def smooth(x):
    return gaussian_filter1d(x,.90,axis=1,mode='nearest')

def geometry(a):
    f = (a.astype('f')/65535.).clip(.025,.98)
    ln = np.log(f)
    q = centered(ln)
    near = np.median(q[:,:,50:68],2)
    far = np.median(q[:,:,68:86],2)
    # Adaptación multiplicativa compartida con la falange, por canal.
    ref = .5*(near+far)
    p = smooth(ln[:,:,:25]-ref[:,:,None])
    return p,ref,near-far

def contrast(p):
    return centered(100.*(p[:,:,:,2]+.45*p[:,:,:,1]-1.45*p[:,:,:,0]))

def target(a):
    return contrast(geometry(a)[0])

def design(a,b):
    p,ref,err = geometry(a)
    c = contrast(p)
    r,g,h = centered(p).transpose(3,0,1,2)*100.
    linear = np.exp(2.2*p)
    red = linear[:,:,:,0]
    base = np.partition(red,4,axis=1)[:,4:5]
    extra = np.maximum(red-base,0.)
    # El límite por canal preserva señal positiva. La hipótesis sin brillo
    # también se mantiene hasta que interviene el modelo de mezcla.
    limit = linear.min(3)
    def subtract(level):
        strength = np.minimum(level*extra,.82*limit)
        return contrast(np.log(np.maximum(.0001,linear-strength[:,:,:,None]))/2.2)
    lo,hi = subtract(.45),subtract(.92)
    # Comparación con la misma entrada sin suponer que gamma sea exacta.
    dif = 100.*centered(linear[:,:,:,2]+.45*linear[:,:,:,1]-1.45*red)
    sat = (a[:,:,:25].max(3)>62000).astype('f')
    power = extra/(.01+red)
    # Las pendientes entre vecinos se estiman dentro de la toma.
    def across(x):
        return x-x.mean(2,keepdims=True)
    def slope(x,y):
        return (across(x)*across(y)).mean(2)/(.36+across(x).var(2))
    rel = r-np.median(r,axis=2,keepdims=True)
    # La capa compartida elige coeficientes locales y una corrección común.
    local = [c/12.,(g-r)/5.,r/8.,(c-lo)/8.,(c-hi)/12.,dif/8.,power,
             (r-rel)/8.,across(c)/7.,(extra*5.),sat,centered(power)]
    stack = np.stack(local,3).astype('f')
    global_ = [*b.transpose(2,0,1),*ref.transpose(2,0,1),*err.transpose(2,0,1),
        *[m(x,2) for x in (c,r,g-r,h-r,lo,hi,dif,extra,power,sat) for m in (np.mean,np.std)],
        slope(r,c),slope(r,h),slope(r,g),slope(r,dif),
        *[np.mean(x,2) for x in p.transpose(3,0,1,2)],
        np.median(base,axis=2)+np.zeros_like(b[:,:,0])]
    obs = np.stack(global_,2).astype('f')
    if not (np.isfinite(obs).all() and np.isfinite(stack).all()):
        raise ValueError('No se pudo normalizar la luz')
    return obs,stack,c,lo

if __name__=='__main__':
    from banco57 import ROOT
    from datos55 import data
    from objetivos56 import SETS
    import sys,time
    for i,k in enumerate(sys.argv[1:] or SETS):
        a,b,t = data(k)
        with np.load(ROOT/f'pares-{k}.npz') as z:
            ids = z['ids']
            clean = z['rgb']
        y = np.concatenate([target(clean[i:i+96]) for i in range(0,len(ids),96)])
        rng = np.random.default_rng(57865+SETS.index(k))
        still = np.flatnonzero([not row[7] for row in t])
        keep = rng.choice(still,min(len(still),len(ids)//2),replace=False)
        use = np.r_[ids,keep]
        obs,local,c,lo = [np.concatenate(p) for p in zip(*[design(a[ix],b[ix]) for ix in np.array_split(use,1+len(use)//96)])]
        goal = np.concatenate([y,c[len(y):]])
        print(k,len(use),len(y),np.abs(c[:len(y)]-y).mean(),np.abs(lo[:len(y)]-y).mean(),flush=True)
        np.savez(ROOT/f'optica-{k}.npz',x=obs,local=local,y=goal,c=c,idx=use,ids=ids,
            hand=[t[j][0] for j in use],glare=[t[j][7] for j in use])
