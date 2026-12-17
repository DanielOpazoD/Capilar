"""Datos para aprender de comparaciones dentro del mismo video. Validación por mano completa."""
import json,os,sys,time
import numpy as np
from banco54 import ROOT,HERE,BANK,save,verify
from preparar54 import training,signal,LAST
from candidato53 import decide
from rasgos54 import features,BASE

def prepare(name):
    assert name in ('curso','anteriores','piloto')
    rows = training(name)
    groups = {r['seed'] for r in rows}
    if name!='piloto':
        for _,ids in BANK.values():
            assert not groups.intersection(ids)
    data = []
    ms = []
    hands,ok,label,weight,use,visit,cases,pause = [],[],[],[],[],[],[],[]
    for n,r in enumerate(rows):
        m = r['reader']
        if not m['calls']:
            continue
        e,d = decide(m)
        dense = signal(r,ROOT if name=='piloto' else LAST)
        ms.append(m)
        assert len(dense)==len(m['calls'])
        data.extend(dense)
        for j,p in enumerate(m['calls']):
            observed = bool(r['T'] and p['at']>=r['start']+r['T']-1.e-7)
            label.append(r['T'] or 0.)
            ok.append(observed)
            hands.append(r['seed'])
            chosen = bool(e and d.get('index')==j)
            use.append(chosen)
            visit.append(j)
            cases.append(n)
            pause.append(float(r['group']=='retoma' and observed))
            weight.append((2.5 if chosen else 1.)/np.sqrt(len(m['calls'])))
    # Calcular por bloques de visitas completas para evitar diferencias entre manos.
    x = features(ms,data)
    x.update(y=np.array(label),ok=np.array(ok),weight=np.array(weight),hands=np.array(hands),
            use=np.array(use),visit=np.array(visit),case=np.array(cases),pause=np.array(pause))
    assert np.isfinite(x['local']).all() and np.isfinite(x['x']).all()
    np.savez(ROOT/f'{name}.npz',**x)
    print(name,len(groups),len(rows),len(ms),len(ok),sum(ok),sum(x['use']&x['ok']),flush=True)

def load(name):
    assert name in ('curso','anteriores','piloto')
    with np.load(ROOT/f'{name}.npz',allow_pickle=False) as f:
        return dict(f)

def material():
    a,b = load('curso'),load('anteriores')
    assert not set(a['hands'])&set(b['hands'])
    b['weight'] *= .75
    out = {k:np.concatenate([v,b[k]]) for k,v in a.items()}
    out['first'][len(a['ok']):] += len(a['ok'])
    out['recent'] = np.arange(len(out['ok']))<len(a['ok'])
    seq = np.unique(out['hands'])
    folds = np.random.default_rng(545401).permutation(len(seq))%5
    out['fold'] = folds[np.searchsorted(seq,out['hands'])]
    return out

if __name__=='__main__':
    verify()
    for name in sys.argv[1:]:
        prepare(name)
