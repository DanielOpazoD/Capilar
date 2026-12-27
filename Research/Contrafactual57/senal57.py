"""Entrada idéntica del reloj contrafactual y su comparación sin reconstruir."""
import numpy as np
from gradiente54 import X,Y,CENTER
from banco57 import ROOT,pool_init
from reconstruir57 import reconstruct
from objetivos56 import SETS
from datos55 import data

def clock_input(c,red,b):
    dt = b[:,1:2,0]-b[:,:1,0]
    med = lambda x: np.median(x,axis=2)
    slope = lambda x: -np.gradient(x,axis=1)/dt
    mean = c.mean(2)
    initial = mean[:,:3].mean(1,keepdims=True).clip(1.5)
    scale = (.4*initial+.6*c[:,:3].mean(1)).clip(1.5)
    norm = c/scale[:,None]
    v = -np.gradient(c,axis=1)/dt[:,:,None]
    rel = -np.gradient(red,axis=1)/dt[:,:,None]
    def plane(x):
        return np.stack([x@X.astype('f'),x@Y.astype('f')],2)/50.
    color,lum = plane(c),plane(red)
    length = lambda x: np.sqrt((x*x).sum(2))
    w = 1./(1.+(np.ptp(red,1)/5.)**2)
    w /= w.sum(1,keepdims=True)
    coh = (norm[:,:2].mean(1)-norm[:,-2:].mean(1))/(.08+np.abs(np.diff(norm,axis=1)).sum(1))
    features = [*b.transpose(2,0,1),mean,med(c),mean/initial,med(norm),med(c[:,:,CENTER]),
       med(c[:,:,~CENTER]),c.std(2),norm.std(2),(w[:,None]*c).sum(2),
       slope(mean),slope(mean)/initial,med(v),v.std(2),(v>0).mean(2),(v<-.5).mean(2),
       (coh[:,None]*norm).mean(2),length(color),length(lum),(color*lum).sum(2),
       med(red),red.std(2),med(rel),rel.std(2),((v-v.mean(2,keepdims=True))*rel).mean(2)]
    f = np.stack(features,2).astype('f')
    if not np.isfinite(f).all():
        raise ValueError('Cronología inválida')
    return f

def views(a,b):
    v = reconstruct(a,b)
    return [clock_input(v[k],v['red'],b) for k in ('clean','raw')],v

def derive(k):
    a,b,labels = data(k)
    outputs = []
    for i in range(0,len(a),96):
        si = slice(i,i+96)
        g,d = views(a[si],b[si])
        outputs.append(g)
    for name,parts in zip(('tejido','observado'),zip(*outputs)):
        x = np.concatenate(parts)
        assert len(x)==len(labels)
        np.save(ROOT/f'{name}-{k}.npy',x)
    print(k,x.shape,flush=True)

if __name__=='__main__':
    import sys
    pool_init()
    for k in sys.argv[1:] or SETS:
        derive(k)
