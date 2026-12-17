"""Análisis en tiempo relativo al candidato. No se consume ningún cuadro posterior a la visita."""
import numpy as np
from banco58 import ROOT,pool_init
from ajustar58 import inputs,vector
from reloj49 import forest
from entrenar53 import fit
from red58 import save_model,load

def features(seq,t):
    row = np.arange(len(seq))
    # Tiempo, media relativa, derivadas y estadísticas espaciales del cambio.
    idx = [6,9,10,11,12,14,16,18,20,21,22,24,25,26,27,28,29,33,34,46,47,48,49,50,51,52,53,54,55,56,60,61]
    z = seq[:,:,idx]
    time = seq[:,:,0]
    def at(v):
        q = ((v-time[:,0])/(time[:,-1]-time[:,0])*45.).clip(0.,45.)
        j = q.astype(int).clip(0,44)
        alpha = (q-j)[:,None]
        return z[row,j]+alpha*(z[row,j+1]-z[row,j])
    out = []
    for h in (.35,.85,1.65):
        l,r = at(t-h),at(t+h)
        out.extend([l,r,l-r])
    out += [at(t),at(.4*t),at(.72*t),at(1.25*t),z[:,:3].mean(1),z[:,-5:].mean(1)]
    return np.concatenate(out,1).astype('f')

def predict(x,p):
    return forest(x,p,'d').mean(1)

def add(items,seq):
    if not items:
        return
    t = np.array([q[-1]['base'][0] for q in items])
    f = np.stack([vector(*q)[1] for q in items])
    z = np.c_[f,features(seq,t)]
    for item,u in zip(items,predict(z,load('ventana58')),strict=True):
        item[-1]['local'] = u.tolist()

def train():
    from ajustar58 import development
    pool_init()
    rows = [r for r in development() if r['x']]
    y = np.load(ROOT/'pliegues.npz')
    ids,goal,ok,seen,spec = y['y'].T
    keys = y['keys'].tolist()
    assert keys==[r['key'] for r in rows]
    f = np.stack([vector(*inputs(q))[1] for q in rows])
    times = dict(zip(keys,y['base'][:,0]))
    data = {}
    for k in ('55','56','57'):
        with np.load(ROOT/f'visitas-{k}.npz') as v:
            names = v['keys'].tolist()
        seq = np.load(ROOT/f'secuencia-{k}.npy')
        df = features(seq,np.array([times.get(key,0.) for key in names]))
        data.update(zip(names,df))
    z = np.c_[f,np.stack([data[key] for key in keys])]
    d = goal-y['base'][:,0]
    assert np.isfinite(z).all()
    target = np.c_[d.clip(-.60,.60),d.clip(-1.40,1.40),((.65-abs(d))/.3).clip(0.,1.),abs(d).clip(0.,1.6)]
    hands = np.unique(ids)
    test = (np.random.default_rng(58721).permutation(len(hands))%5)[np.searchsorted(hands,ids)]
    oof = np.zeros_like(target)
    for j in range(6):
        train = (test!=j)&(ok>0.)
        assert not set(ids[train])&set(ids[test==j])
        weights = ((1.+2.*seen)*(1.+.3*spec))[train]
        p = fit(z[train],target[train],weights,'d',118 if j<5 else 244,7,.12)
        if j<5:
            oof[test==j] = predict(z[test==j],p)
        print(j,z.shape,flush=True)
    np.save(ROOT/'cruce.npy',oof)
    save_model('ventana58',p)

if __name__=='__main__':
    train()
