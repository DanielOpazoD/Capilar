"""Aprender qué reloj añadir al consenso con una segunda lectura del mismo dedo."""
from hashlib import sha256
import numpy as np
from rasgos54 import BASE
from relacion54 import family
from riesgo54 import load_weights
from reloj49 import forest
from banco54 import ROOT,HERE

def other(d,q):
    t,cost,hit,x = family(d,q)
    offset = t-t[:,BASE:BASE+1]
    wide = np.abs(offset[:,-1])
    spread = np.c_[wide,offset[:,-1].clip(-.5,.5),hit,cost,
                np.std(t[:,[0,3,4,9,10]],1),t,offset[:,:10],d['span']]
    # Contexto óptico y desacuerdo de la fase visible, sin reposo ni acción de 53.
    return np.c_[x,spread,d['x'][:,:52],d['local'][:,BASE,13:34],
        d['image'][:,::12,:4].reshape(len(t),-1)].astype('f'),t

def signals(x,p):
    return forest(x,p,'f').mean(1)

def learn():
    from aprender54 import material,load
    from entrenar53 import fit
    d = material()
    a,b = [dict(np.load(ROOT/f'huella-{k}.npz')) for k in ('curso','anteriores')]
    with np.load(ROOT/'campo-base.npz') as base:
        src = set(base['ids'])
    ids = np.concatenate([np.load(ROOT/f'campo-{k}.npz')['ids'] for k in ('curso','anteriores')])
    assert np.array_equal(ids,d['hands']) and not src.intersection(ids)
    q = {k:np.concatenate([a[k],b[k]]) for k in a}
    x,t = other(d,q)
    mid = t[:,BASE]
    end = t[:,-1]
    test = np.stack([mid,.5*(mid+end),end],1)
    z = d['y'][:,None]-test
    e = abs(z)
    gap = abs(mid-end)
    h = np.clip((.65-e)/.30,0.,1.)
    def advantage(a,b):
        return (e[:,a]-e[:,b]+.33*(h[:,b]-h[:,a]))/(gap+.25)
    target = np.c_[advantage(0,2),advantage(0,1),advantage(1,2),np.tanh(z/.45),h,e.clip(0.,2.)]
    out = np.zeros_like(target)
    w = d['weight']*(gap+.14).clip(.2,1.2)**.45
    for fold in range(6):
        tr = (d['fold']!=fold)&d['ok']
        val = d['fold']==fold
        p = fit(x[tr],target[tr],w[tr],'f',144 if fold<5 else 256,11,.22)
        if fold<5:
            out[val] = signals(x[val],p)
        print(fold,flush=True)
    path = ROOT/'contraste54.npz'
    np.savez_compressed(path,**p)
    (HERE/'contraste.sha256').write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')
    j = load('piloto')
    with np.load(ROOT/'huella-piloto.npz') as qq:
        trial = signals(other(j,qq)[0],p)
    np.savez(ROOT/'comparacion.npz',oof=out,piloto=trial)

if __name__=='__main__':
    learn()
