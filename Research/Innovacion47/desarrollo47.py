"""Lecturas históricas de la ronda 46, para diseño y estimación secundaria."""
import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from preparar46 import read
from datos47 import development
from banco47 import ROOT,save
from consenso45 import reference,residual,tint
from doble45 import passes

def view(v,ref):
    d = v['data']
    return dict(at=v['at'],t=v['t'],score=v['score'],end=v['end'],check=passes(v),
           veto=bool(v['veto']),tone=tint(residual(ref,v['at'])),
           **{k:d[k] for k in ('early','p','halt','rank_rho','amp','support','agree','loc','onset','color','net','moving','sigma')})

def history(views,z):
    ref = reference(z)
    return [view(v,ref) for v in views]

def job(j):
    folder,r,_ = j
    old,views,z = read(folder,r['key'])
    return dict(r={k:r[k] for k in ('T','group','start','seed','key','glove','level','bank')},
          base=r['predictions']['46']['value'],previous=r['predictions']['45E']['value'],
          m=z['m'] if z else None,views=history(views,z))

def iterate(blind=False):
    rows = json.loads((ROOT/'historico.json').read_text())
    with np.load(ROOT/'desarrollo.npz',allow_pickle=False) as f:
        data = dict(f)
    with np.load(ROOT/('sin.npz' if blind else 'con.npz'),allow_pickle=False) as f:
        preds = dict(f)
    idx = {v:i for i,v in enumerate(data['keys'])}
    for h in rows:
        i = idx.get(h['r']['key'])
        if i is None:
            yield h,None,None
        else:
            s = {k:data[k][i] for k in ('x','y','guard','issued','live')}
            s.update(m=h['m'],has=bool(data['labels'][i,0,8]))
            yield h,s,{k:v[i] for k,v in preds.items()}

if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        items = list(pool.map(job,development(),chunksize=10))
    print(len(items))
    save(ROOT/'historico.json',items)
