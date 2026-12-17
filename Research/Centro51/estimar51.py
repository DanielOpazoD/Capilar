"""Relojes gemelos. La entrada del veto nunca llega a la estimación de segundos."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
from scipy.ndimage import gaussian_filter1d
from reloj49 import forest
from banco51 import HERE,ROOT

def features(batch,view):
    u = batch['u'][:,view]
    span = batch['at']-batch['onset']
    t = .6+(span[:,None]-.76)*np.linspace(0.,1.,31)
    f = [batch['x'][:,view]]
    phases = []
    for k in (0,1,5,6):
        s = gaussian_filter1d(u[:,:,k],.90,axis=1,mode='nearest')
        y = s/np.maximum(.7, .75*s[:,0]+.25*s[:,1])[:,None]
        i = np.arange(len(s))
        arc = []
        for cut in (.8,.6,.4,.25,.15,.1):
            below = y<=cut
            j = np.where(below.any(1),below.argmax(1),30).clip(1,30)
            q = y[i,j-1]
            a = np.clip((q-cut)/np.maximum(.01,q-y[i,j]),0.,1.)
            arc.append(t[i,j-1]+a*(t[i,j]-t[i,j-1]))
        phases.append(np.stack(arc,axis=1))
        f += [np.diff(y,axis=1)[:,::2],np.std(y[:,-5:],axis=1,keepdims=True)]
    clocks = np.concatenate(phases,axis=1)
    x = np.concatenate(f+[clocks],axis=1)
    return x.astype('f'),clocks

def residual(batch,view):
    x,clocks = features(batch,view)
    ctx = batch['info']
    # Comparar el cruce anterior con la historia visible en este mismo prefijo.
    t = ctx[:,1:2]
    length = batch['at']-batch['onset']
    k = np.rint((t[:,0]-.6)*30./(length-.76)).astype(int).clip(0,30)
    u = batch['u'][:,view]
    i = np.arange(len(u))
    local = np.c_[u[i,k],u[i,(k-2).clip(0)]-u[i,(k+2).clip(max=30)]]
    return np.c_[ctx,x,clocks-t,local].astype('f')

@lru_cache(None)
def model(view):
    h,file = (HERE/'pesos.sha256').read_text().splitlines()[view].split()
    path = ROOT/file
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError('Pesos distintos de los evaluados')
    with np.load(path,allow_pickle=False) as f:
        return dict(f)

def predict(batch,view=0):
    m = model(view)
    x,_ = features(batch,view)
    t = forest(x,m,'t')
    h = forest(residual(batch,view),m,'h')
    g = batch['g'][:,view]
    veto = np.stack([forest(np.c_[x,g[:,j]],m,'p').mean(1) for j in range(3)],1)
    return dict(clock=.5*(np.mean(t,1)+np.median(t,1)),sd=t.std(1),p=veto.min(1),p0=veto[:,0],
         correction=np.median(h,1),average=h.mean(1),spread=h.std(1),contrast=np.median(batch['u'][:,view,:2,1],1))
