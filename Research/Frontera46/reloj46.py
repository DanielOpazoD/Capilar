"""Fechar una observación ya autorizada tiene otra distribución que pronosticar."""
from hashlib import sha256
import numpy as np
from functools import lru_cache
from pathlib import Path
from banco46 import ROOT
from bosque46 import forest
FILE = ROOT/'fechar.npz'

@lru_cache(None)
def load():
    if sha256(FILE.read_bytes()).hexdigest()!=Path(__file__).with_name('modelos.sha256').read_text().splitlines()[2].split()[0]:
        raise ValueError('Cambio en el reloj de confirmación')
    with np.load(FILE,allow_pickle=False) as z:
        return dict(z)

def combine(x,p):
    # La columna 0 es la fecha propuesta sin ningún dato de reposo.
    return np.column_stack([x,p[:,:16],p[:,16:48:3],p[:,79:99:2]])

def predict(arr,w):
    adj = forest(arr,w,'c')[:,:,0]
    return np.column_stack([adj.mean(1),np.median(adj,axis=1),adj.std(1)])

def train():
    from entrenar46 import fit,examples,trainable,BANKS,save,source
    with np.load(ROOT/'formas.npz',allow_pickle=False) as d:
        signals = {(str(k),t):x for k,t,x in zip(d['k'],d['t'],d['x'],strict=True)}
    a = []
    for bank in BANKS:
        with np.load(ROOT/(bank+'.npz'),allow_pickle=False) as d:
            a.append(dict(d))
    x,y,k,t = [np.concatenate([z[name] for z in a]) for name in ('x','y','k','t')]
    cases = {r['key']:dict(r,bank=b) for r,b in examples()}
    eligible = {}
    for key,r in cases.items():
        if not trainable(r) or r['T'] is None:
            continue
        row,s,_ = source(key)
        for v in row['views']:
            if (v['score']>.38 and v['data']['amp']>.035 and v['data']['loc']<.55
                     and v['data']['rank_rho']>.24 and v['at']>r['start']+r['T']):
                eligible[(key,v['at'])] = r['T']-v['t']
    ids = [i for i in range(len(t)) if (k[i],t[i]) in signals]
    keys = [(k[i],t[i]) for i in ids]
    arr = combine(x[ids],np.stack([signals[q] for q in keys]))
    target = np.array([eligible.get(q,0.) for q in keys])
    use = np.array([q in eligible for q in keys])
    w,g = fit(arr,target.clip(-4.,8.),use,'c')
    np.savez_compressed(FILE,**w)
    print(len(eligible),use.sum(),sha256(FILE.read_bytes()).hexdigest())
    mask = np.array([not trainable(cases[key]) for key,at in keys])
    dev = {}
    val = predict(arr[mask],w)
    assert np.allclose(val[:,0],g.predict(arr[mask]).ravel(),atol=1.e-5)
    for i,u in zip(np.flatnonzero(mask),val,strict=True):
        key,at = keys[i]
        dev.setdefault(str(key),{})[str(at)] = u.tolist()
    save(ROOT/'dev_clock.json',dev)

if __name__=='__main__':
    train()
