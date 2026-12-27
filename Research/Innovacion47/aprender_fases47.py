"""Expertos de tiempo óptico. La selección de experto incorpora las innovaciones."""
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
import torch
from ciclo47 import batch,models
from banco47 import ROOT,save
from entrenar46 import fit
from fases47 import features,evaluate,WEIGHTS,predict
from desarrollo47 import iterate

def course():
    torch.set_num_threads(3)
    with np.load(ROOT/'curso.npz',allow_pickle=False) as z:
        data = dict(z)
    index = {k:i for i,k in enumerate(data['keys'])}
    rows = [r for r in json.loads((ROOT/'visitas.json').read_text())
            if r['key'] in index and r['seed']%11!=0]
    items = []
    for start in range(0,len(rows),48):
        pack = rows[start:start+48]
        ids = [index[r['key']] for r in pack]
        x = {k:data[k][ids] for k in ('x','y','guard','issued')}
        net = batch(x,models())
        for j,r in enumerate(pack):
            p = {k:v[j] for k,v in net.items()}
            s = {k:data[k][ids[j]] for k in ('live','issued','x','y')}
            s['m'] = r['m']
            for v in r['views']:
                if v['loc']>.55 or v['onset']>.2 or v['amp']<.032:
                    continue
                q = features(s,p,v)
                if q is None:
                    continue
                pos = r['T'] and v['at']>=r['start']+r['T']
                label = ['normal','retoma','frontera'].index(r['group']) if pos and r['group']!='supera' else 3
                items.append((*q,label,(r['T'] or 0.)-v['t'],r['seed']))
    a,b,labels,times,g = map(np.asarray,zip(*items,strict=True))
    print(len(set(g)),a.shape,b.shape,np.bincount(labels),flush=True)
    np.savez(ROOT/'fases_curso.npz',a=a,b=b,labels=labels,times=times,g=g)

def train():
    with np.load(ROOT/'fases_curso.npz',allow_pickle=False) as z:
        a,b,y,d = [z[k] for k in ('a','b','labels','times')]
    w = {}
    state = np.eye(4)[y]
    model,reg = fit(b,state,np.ones(len(a),dtype=bool),'state')
    w.update(model)
    for j,key in enumerate(('normal','retoma','frontera','mezcla')):
        use = (y==j) if j<3 else (y<3)
        q,f = fit(a,d.clip(-6,8),use,key)
        w.update(q)
    np.savez_compressed(WEIGHTS,**w)
    print(sha256(WEIGHTS.read_bytes()).hexdigest(),flush=True)
    for blind in (False,True):
        cache = {}
        for h,s,p in iterate(blind):
            t = predict(s,p,h['views'],w,blind)
            cache[h['r']['key']] = t
        save(ROOT/('sin_fases.json' if blind else 'con_fases.json'),cache)

if __name__=='__main__':
    course()
    train()
