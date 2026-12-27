"""Errores y probabilidad de acierto por experto. El reposo solo puede impedir la emisión."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
from banco60 import ROOT,HERE
from entrenar53 import fit
from reloj49 import forest

def save(name,m):
    path = ROOT/(name+'.npz')
    np.savez_compressed(path,**m)
    (HERE/(name+'.sha256')).write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')

@lru_cache(None)
def load(name):
    h,f = (HERE/(name+'.sha256')).read_text().split()
    if f!=name+'.npz' or sha256((ROOT/f).read_bytes()).hexdigest()!=h:
        raise ValueError('Pesos incompatibles')
    with np.load(ROOT/f,allow_pickle=False) as p:
        return dict(p)

def fold(y):
    ids = y[:,0]
    uid = np.unique(ids)
    return (np.random.default_rng(60407).permutation(len(uid))%5)[np.searchsorted(uid,ids)]

def evidence(c,f):
    base = c[:,:1]
    return np.c_[c,c-base,abs(c-base),np.median(c,1),c.std(1),np.ptp(c,1),f].astype('f')

def target(c,y):
    d = y[:,1,None]-c
    # Aprender la dirección y el tamaño del sesgo y la pérdida de cada experto.
    return np.c_[d[:,:1].clip(-.48,.48),d[:,:1].clip(-1.25,1.25),d.clip(-1.65,1.65),
        abs(d).clip(0.,2.),((.62-abs(d))/.24).clip(0.,1.)].astype('f')

def estimate(c,f,g,y,learn,n):
    valid = (y[:,2]>0)&learn
    weights = (1.+1.2*y[:,3])
    x = evidence(c,f)
    labels = target(c,y)
    p = fit(x[valid],labels[valid],weights[valid],'r',n,5,.17)
    p.update(fit(x[valid],labels[valid,:2],weights[valid],'d',n,6,.20))
    p.update(fit(np.c_[x,g][learn],y[learn,2],np.ones(learn.sum()),'v',n,4,.23))
    return p

def apply(c,f,g,p):
    x = evidence(c,f)
    res = forest(x,p,'r')
    delta = forest(x,p,'d')
    guard = forest(np.c_[x,g],p,'v')
    return np.c_[delta.mean(1),delta[:,:,0].std(1),guard.mean(1),guard.std(1),res.mean(1)]

def validate(c,f,g,y,n=72,export=False):
    part = fold(y)
    predictions = np.empty((len(c),7+3*c.shape[1]))
    for j in range(6 if export else 5):
        train = part!=j
        assert not set(y[train,0])&set(y[~train,0])
        p = estimate(c,f,g,y,train,n if j<5 else 224)
        if j<5:
            predictions[~train] = apply(c[~train],f[~train],g[~train],p)
        else:
            save('selector60',p)
        print('pliegue',j,flush=True)
    return predictions

if __name__=='__main__':
    from banco60 import pool_init
    pool_init()
    with np.load(ROOT/'anterior.npz') as z:
        c,f,g,y = (z[k] for k in ('times','f','g','y'))
    a = validate(c,f,g,y,56)
    np.savez(ROOT/'desarrollo-base.npz',c=c,y=y,g=g,a=a)
