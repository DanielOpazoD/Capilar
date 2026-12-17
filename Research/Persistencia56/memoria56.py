"""Reloj por prefijo y diagnóstico auxiliar de cuánta señal puede atribuirse a la luz."""
from functools import lru_cache
from hashlib import sha256
import torch
import numpy as np
from banco56 import ROOT,HERE
from dinamica55 import Phase
from red55 import standard

@lru_cache(None)
def weights(name):
    h,f = (HERE/(name+'.sha256')).read_text().split()
    if f!=name+'.npz' or sha256((ROOT/f).read_bytes()).hexdigest()!=h:
        raise ValueError('El modelo de persistencia no coincide con su firma.')
    with np.load(ROOT/f,allow_pickle=False) as z:
        return dict(z)

@lru_cache(None)
def nets(name):
    p = weights(name)
    result = []
    for i in range(int(p['count'].item())):
        net = Phase(len(p['mu']))
        net.load_state_dict({k:torch.tensor(p[str(i)+k]) for k in net.state_dict()})
        result.append(net.eval())
    return result

@torch.no_grad()
def predict(x,name='memoria',curves=False):
    inp = standard(x,weights(name))
    outcomes = [net(inp) for net in nets(name)]
    post,s,v = [torch.stack(g).numpy() for g in zip(*[(a.softmax(1),b.sigmoid(),c.sigmoid()) for a,b,c in outcomes])]
    mean = post.mean(0)
    times = x[:,:,0]
    def quantile(p,q):
        return np.array([np.interp(q,g,t) for g,t in zip(p.cumsum(1)-.5*p,times)])
    t = quantile(mean,.5)
    dt = abs(times-t[:,None])
    a = np.c_[t,s.mean(0),(mean*dt).sum(1),(mean*((.60-dt)/.20).clip(0.,1.)).sum(1),
          np.std([quantile(p,.5) for p in post],0),quantile(mean,.10),quantile(mean,.90)]
    keys = ['time','visible','resume','glare','mad','hit','dispersion','q10','q90']
    pred = []
    for row,u in zip(a,v.mean(0)):
        r = dict(zip(keys,row.tolist(),strict=True))
        debt,pulse = u.T
        r.update(remaining=float(debt[-3:].mean()),peak=float(pulse.max()),tail=float(pulse[-3:].mean()),
            amplitude=float(debt[:3].mean()-debt[-3:].mean()),slope=float(debt[-8:-4].mean()-debt[-3:].mean()))
        if curves:
            r.update(debt=debt.tolist(),light=pulse.tolist())
        pred.append(r)
    return pred

def predict_all(x):
    a,b = (predict(x,name) for name in ('memoria','testigo'))
    return [dict(memoria=q,testigo=w) for q,w in zip(a,b,strict=True)]

def historic():
    from muestras56 import previous
    from banco56 import pool_init,save
    pool_init()
    a = previous()
    with np.load(ROOT/'historico.npz') as z:
        assert z['keys'].tolist()==[r['key'] for r in a]
        x,ids,ats = z['x'],z['idx'],z['at']
    out = {}
    for i in range(0,len(x),128):
        for j,t,v in zip(ids[i:i+128],ats[i:i+128],predict_all(x[i:i+128]),strict=True):
            out[a[j]['key']] = dict(v,at=float(t))
    save(ROOT/'prediccion.json',out)
    print(len(out),flush=True)

if __name__=='__main__':
    historic()
