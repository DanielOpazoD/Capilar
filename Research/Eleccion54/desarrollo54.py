"""Comparaciones de desarrollo. No abre las cuatro particiones de examen."""
import json
import numpy as np
from aprender54 import material,load
from banco54 import ROOT,HERE,save
from preparar54 import training
from candidato53 import decide
from contraste54 import other
from elegir54 import combine
from rasgos54 import BASE

def summary(y,values):
    x = abs(y-values)
    return dict(n=len(x),hits=int((x<.50).sum()),mae=float(x.mean()))

def clusters(row,k,t):
    u = row['reader']['trust'][k]
    w = np.array(u['council']['weights'])
    ordered = np.argsort(t[:BASE])
    result = []
    for ids in np.split(ordered,np.flatnonzero(np.diff(t[ordered])>.50)+1):
        a = np.maximum(w[ids],1.e-4)
        val = ids[np.searchsorted(np.cumsum(a),.5*a.sum())]
        result.append(t[val])
    return result

def experiment(name):
    pilot = name=='piloto'
    key = 'piloto' if pilot else 'oof'
    d = load(key) if pilot else material()
    data = [dict(np.load(ROOT/f'huella-{k}.npz')) for k in (['piloto'] if pilot else ['curso','anteriores'])]
    q = {k:np.concatenate([b[k] for b in data]) for k in data[0]}
    _,t = other(d,q)
    x = np.load(ROOT/'comparacion.npz')[key]
    model,w = combine(t,x,q['visible'])
    with np.load(ROOT/f'pares-{key}.npz') as p,np.load(ROOT/f'red-{key}.npz') as a:
        candidates = dict(antes=t[:,BASE],fase=t[:,9],malla=t[:,-1],fijo=.55*t[:,BASE]+.45*t[:,-1],
             fijo_con_veto=np.where(q['visible']>=.75,.55*t[:,BASE]+.45*t[:,-1],t[:,BASE]),aprendido=model)
        for k,v in [('panel',p['panel']),('local',p['local']),('pares',a['pair'])]:
            candidates[k] = t[np.arange(len(t)),v.argmax(1)]
    rows = training(name)
    mask = d['use']&d['ok']
    if not pilot:
        mask &= d['recent'] if name=='curso' else ~d['recent']
    idx = np.flatnonzero(mask)
    groups = np.array([min(abs(np.array(clusters(rows[d['case'][i]],d['visit'][i],t[i]))-d['y'][i])) for i in idx])
    y = d['y'][idx]
    bad = abs(y-t[idx,BASE])>=.5
    clocks = np.min(abs(t[idx,:BASE]-y[:,None]),axis=1)
    return dict(hands=len({r['seed'] for r in rows}),videos=len(rows),
       scores={k:summary(y,b[idx]) for k,b in candidates.items()},failed=int(bad.sum()),
       group_possible=int((bad&(groups<.50)).sum()),expert_possible=int((bad&(clocks<.50)).sum()),
       spatial_majority=int((w[idx]>.50).sum()),preserved=int((w[idx]==0.).sum()))

if __name__=='__main__':
    results = {k:experiment(k) for k in ['curso','anteriores','piloto']}
    (HERE/'datos').mkdir(exist_ok=True)
    (HERE/'datos'/'Desarrollo.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
    print(results)
