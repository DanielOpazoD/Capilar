"""Una distribución de discrepancias respecto a 52 para comparar la fase y los otros nueve relojes."""
from functools import lru_cache
from hashlib import sha256
import json
import numpy as np
from banco53 import HERE,ROOT,save
from reloj49 import forest

GRID = np.arange(-3.,3.101,.15)

def context(d,vec):
    t = d['t']
    return np.c_[d['x'],vec,vec[:,0,None]-t,vec[:,2,None]-t,vec[:,0]-vec[:,2],vec[:,4]*vec[:,9]].astype('f')

def posterior(x,p):
    # Las etiquetas son CDF suavizadas del error con signo, cada árbol estima una CDF monótona.
    f = forest(x,p,'d').mean(1).astype(float)
    bins = np.diff(np.c_[np.zeros(len(f)),f,np.ones(len(f))],axis=1).clip(0.)
    return bins/bins.sum(1,keepdims=True)

def choose(t,ph,mass):
    a = GRID[0]-.075+np.arange(len(mass))*.15+t[0]
    centers = np.array([*t,ph[0]])
    residuals = abs(centers[:,None]-a)
    loss = (residuals.clip(0.,3.)+.48*np.clip((residuals-.35)/.30,0.,1.))@np.array(mass)
    weights = np.exp(-(loss-loss.min())*15.)
    weights /= weights.sum()
    mid = np.interp(.50,np.cumsum(mass)-.5*np.array(mass),a)
    return dict(first=int(np.argmin(loss)),blend=float(centers@weights),median=float(mid),
            weights=weights.tolist(),advantage=float(loss[0]-loss.min()))

@lru_cache(None)
def load():
    h,file = (HERE/'consejo.sha256').read_text().split()
    path = ROOT/file
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError('Revisar pesos del consenso')
    with np.load(path,allow_pickle=False) as a:
        return dict(a)

def apply(rows,probs):
    for r in rows:
        m = r['reader']
        for u,i in zip(m['trust'],m['ix'],strict=True):
            u['council'] = choose(u['t'],u['phase'],probs[i])

def train():
    from scipy.special import expit
    from entrenar53 import prepared,target,fit
    xrows = {}
    for name in ('historia','piloto'):
        rows,d = prepared(name)
        ready = json.loads((ROOT/f'{name}-ready.json').read_text())
        assert [r['key'] for r in ready]==[r['key'] for r in rows]
        ph = np.array([u['phase'] for r in ready for u in r['reader']['trust']])
        xrows[name] = (ready,context(d,ph))
        if name=='historia':
            y = target(rows,d)
    x = xrows['historia'][1]
    with np.load(ROOT/'particiones.npz') as a:
        cut = a['split']
    cdf = expit((GRID-y['resid'][:,None])/.082)
    out = np.empty((len(cut),len(GRID)+1))
    for k in range(6):
        use = (cut!=k)&y['ok']
        p = fit(x[use],cdf[use],y['weight'][use],'d',96 if k<5 else 256,4,.22)
        if k<5:
            out[cut==k] = posterior(x[cut==k],p)
        print(k,flush=True)
    path = ROOT/'consejo.npz'
    np.savez_compressed(path,**p)
    (HERE/'consejo.sha256').write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')
    for name,(rows,z) in xrows.items():
        apply(rows,out if name=='historia' else posterior(z,p))
        save(ROOT/f'{name}-consejo.json',rows)

if __name__=='__main__':
    train()
