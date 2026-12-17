"""Diagnóstico para desarrollo previo al examen. No abrir la serie de 47."""
import json
import numpy as np
from desarrollo47 import iterate
from banco47 import ROOT
from decidir47 import event
from examenB45 import isolated

def source(blind=False):
    cache = json.loads((ROOT/('sin_fases.json' if blind else 'con_fases.json')).read_text())
    for h,s,p in iterate(blind):
        phases = {int(i):a for i,a in cache[h['r']['key']].items()}
        yield h,s,p,phases

def run(items,**kwargs):
    out = []
    for h,s,p,phase in items:
        r = h['r']
        e = event(h['base'],h['views'],s,p,phase,**kwargs)
        a,b = isolated(h['base'],r),isolated(e,r)
        out.append((r,a,b))
    return out

def stats(rows):
    ok = [b for r,a,b in rows if b['ok']]
    com = [(a['error'],b['error']) for r,a,b in rows if b['ok'] and a['ok']]
    return [len(ok),sum(b['fp'] for r,a,b in rows),sum(b['fp'] and not a['fp'] for r,a,b in rows),
         sum(b['hit'] for b in ok),sum(b['hit'] and b['late']<5 for b in ok),
         round(float(np.mean([b['error'] for b in ok])),3),*np.round(np.mean(com,0),3).tolist()]

if __name__=='__main__':
    items = list(source())
    for cut,low in [(2.,0.),(.95,0.),(.95,.35),(.93,.40)]:
        cases = run(items,cut=cut,low=low)
        print(cut,low,stats(cases),flush=True)
        print(*(stats([h for h in cases if h[0]['group']==k]) for k in ('normal','retoma','frontera')))
