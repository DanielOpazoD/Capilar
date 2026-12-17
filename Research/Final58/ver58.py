"""Representación por prefijo en desarrollo y en ejecución vídeo a vídeo."""
import sys
import numpy as np
from campo58 import sequence
from red58 import predict
from huella58 import match,veto
from banco58 import ROOT,save,pool_init
from historico58 import history

def perceive(a,b,r,u,seq=None,curves=False):
    z = sequence(a,b) if seq is None else seq
    t = predict(z,'media58',curves)
    g = predict(z,'campo58',curves)
    pos = match(a)
    pre = veto(a,r,u)
    # Posiciones de la secuencia, desde el campo reconstruido hasta la velocidad.
    ii = [6,7,8,10,13,14,15,16,17,20,23,26,29,32,42,48,55,60]
    end = np.concatenate([op(z[:,when,ii],axis=1) for when,op in
       [(slice(None,4),np.mean),(slice(-7,None),np.mean),(slice(-7,None),np.std)]],1)
    sat = (a[:,:,:25]>63500).mean((1,2,3))
    results = []
    for broad,space,s,h,m,p,f in zip(t,g,u,pos,pre,end,sat,strict=True):
        results.append(dict(onset=float(s[0]),at=float(s[1]),media=broad,campo=space,
               shape=h.tolist(),pre=m.tolist(),tail=p.tolist(),sat=float(f),quality=s[3:].tolist()))
    return results

def load(k):
    rows = history(k)
    import json
    info = json.loads((ROOT/f'observacion-{k}.json').read_text())
    for r in rows:
        r['x'] = info.get(r['key'])
    return rows

def batch(z,seq=None):
    out = {}
    for j in range(0,len(z['idx']),128):
        ix = slice(j,j+128)
        inputs = [z[k][ix] for k in ('a','b','r','u')]
        arr = perceive(*inputs,seq=seq[ix] if seq is not None else None)
        out.update(zip(z['keys'][ix],arr,strict=True))
    return out

if __name__=='__main__':
    pool_init()
    for k in sys.argv[1:] or ['55','56','57']:
        with np.load(ROOT/f'visitas-{k}.npz') as data:
            z = dict(data)
        info = batch(z,np.load(ROOT/f'secuencia-{k}.npy'))
        save(ROOT/f'observacion-{k}.json',info)
        print(k,len(info),flush=True)
