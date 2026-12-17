"""Corrección del sesgo y estimación del error sin usar el color de reposo."""
from hashlib import sha256
import numpy as np
from banco56 import HERE,ROOT
from reloj49 import forest
from candidato55 import decide,EPS
from memoria56 import weights

def candidates(m,e,d,t):
    i = d.get('index',0)
    if not m['calls'] or abs(m['calls'][i]['at']-t)>EPS:
        return None
    return i

def features(m,e,d,v):
    a,b = v['memoria'],v['testigo']
    i = candidates(m,e,d,v['at'])
    x,y = a['time'],b['time']
    t = e['t90'] if e else (m['selection'][i]['time'] if i is not None else (x+y)*.5)
    key = ('time','visible','resume','glare','mad','hit','dispersion','q10','q90','remaining','peak','tail','amplitude','slope')
    vec = [*[a[k] for k in key],*[b[k] for k in key],x-t,y-t,abs(x-t),abs(y-t),x-y,abs(x-y),
           a['glare']-b['glare'],a['visible']-b['visible'],t,v['at']-m['m']['onset']-t]
    if i is not None:
        p = m['calls'][i]
        c = m['selection'][i]
        u = m['trust'][i]
        f = [c['time'],c['time']-t,p['continuous']-t,p['age']-t,p['net']-t,p['amplitude'],p['contrast'],
            p['width'],p['seq'][1],u['phase'][0]-t,u['phase'][4],u['resume'],u['noise'],
            u['variation'],u['gap'],u['spread'],c['visible'],*p['state']]
        assert len(f)==17+len(p['state'])
        # Resumir el estado en sus primeros dos componentes para admitir mapas ausentes.
        vec.extend([1.,*f[:19]])
    else:
        vec.extend([0.]*20)
    return t,np.array(vec,dtype='f')

def infer(x,p):
    a = forest(x,p,'r')
    return np.c_[a.mean(1),np.median(a[:,:,0],1),a[:,:,0].std(1)]

def train():
    import json
    from muestras56 import previous
    from entrenar53 import fit
    rows = previous()
    prior = json.loads((ROOT/'prediccion.json').read_text())
    a,t,keys = [],[],[]
    for r in rows:
        m = r['reader']
        e,d = decide(m)
        v = prior.get(r['key'])
        if not v or not r['T'] or r['start']+r['T']>v['at']+EPS:
            continue
        base,vec = features(m,e,d,v)
        a.append(vec)
        keys.append(r['key'])
        t.append([r['seed'],r['T'],base,float(bool(e)),float(r['spec'])])
    x,t = np.stack(a),np.array(t)
    assert np.isfinite(x).all()
    ids = np.unique(t[:,0])
    folds = np.random.default_rng(5638).permutation(len(ids))%5
    split = folds[np.searchsorted(ids,t[:,0])]
    dif = t[:,1]-t[:,2]
    y = np.stack([dif.clip(-1.4,1.4),dif.clip(-.55,.55),dif.clip(-3.,3.),
              np.clip((.65-abs(dif))/.30,0.,1.),abs(dif).clip(0.,2.)],1)
    weight = 1.+1.45*t[:,3]
    oof = np.zeros((len(x),7))
    for k in range(6):
        use = split!=k
        assert not set(t[~use,0]).intersection(t[use,0])
        p = fit(x[use],y[use],weight[use],'r',110 if k<5 else 260,6,.42)
        if k<5:
            oof[~use] = infer(x[~use],p)
    print('Calibración',len(x),len(ids),int(t[:,3].sum()),flush=True)
    np.savez(ROOT/'pliegues.npz',oof=oof,t=t,keys=keys)
    path = ROOT/'ajuste.npz'
    np.savez_compressed(path,**p)
    (HERE/'ajuste.sha256').write_text(sha256(path.read_bytes()).hexdigest()+'  ajuste.npz\n')

if __name__=='__main__':
    train()
