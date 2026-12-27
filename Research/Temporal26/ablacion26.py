"""Diagnósticos posteriores al cierre. Nunca cambian la salida de los lectores."""
from pathlib import Path
import sys
import json
import joblib
import numpy as np
import torch
from evaluar26 import group_by_scene,performance,error,q,avg
from auditoria26 import load
from lector26 import infer,bundle
from relojes26 import SPLIT,pairs,corr_stats


def analyze(w,s,cut):
    rows=load(w,s,cut)
    with np.load(w/(s+'.npz')) as f:
        keys=f['keys']
        y=f['x']
        index={r['key']:r for r in rows}
        if any(index[k]['hash']!=h for k,h in zip(keys,f['hashes'])):
            raise ValueError('Huella del vídeo')
    for family,method in [('duracion','paired'),('ablacion','free')]:
        estimates=infer(y,bundle(w/family))[0]
        for k,r in zip(keys,estimates):
            index[k]['p'][method]=r['net']
    common=[r for r in rows if not r['control'] and 'candidate' in r['p']]
    info={m:performance(common,m) for m in ['paired','free']}
    groups=group_by_scene(rows)
    weights=np.random.default_rng(26401).multinomial(len(groups),np.full(len(groups),1/len(groups)),10000)
    raw={k:corr_stats(groups,k,weights) for k in ['net','paired','free']}
    if s==SPLIT:
        for g in groups:
            for r in g.values():
                if 'candidate' not in r['p']:
                    r['p'].pop('paired',None)
                    r['p'].pop('free',None)
        return dict(signals=info,raw=raw,pairs={k:pairs(groups,k) for k in ('paired','free')})
    same={}
    for k in ('old','value','candidate','dual','safe'):
        both=[(g['igual'],g['limpio']) for g in groups if
              all(g[v]['p'].get(k) is not None for v in ('igual','limpio'))]
        same[k]=dict(n=len(both),maeEqual=avg([error(a,k) for a,b in both]),
                     maeClean=avg([error(b,k) for a,b in both]),
                     median=q([abs(a['p'][k]-b['p'][k]) for a,b in both]))
    return dict(signals=info,raw=raw,equal=same)


if __name__=='__main__':
    torch.set_num_threads(4)
    w,o=map(Path,sys.argv[1:3])
    _,cutoff=joblib.load(w/'cromatico.joblib')
    results={s:analyze(w,s,cutoff) for s in ('prueba','externo','replica','auditoria',SPLIT)}
    (o/'Ablacion.json').write_text(json.dumps(results,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    for s,d in results.items():
        print(s,[(m,v['hits'],v['mae']) for m,v in d['signals'].items()])
    print(results[SPLIT]['pairs'])
