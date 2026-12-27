"""Análisis complementario tras la comparación fijada. Una unidad por escena."""
from pathlib import Path
import json
import sys
import numpy as np
from sklearn.metrics import roc_auc_score
from evaluar26 import error,read,group_by_scene,performance
from veto27 import SETS


def study(z,s):
    seed,n,m=SETS[s]
    index=read(z/s/'truth.jsonl',n*m)
    pred=read(z/s/'pred27.jsonl',n*m)
    for k,r in index.items():
        if r['hash']!=pred[k]['hash']:
            raise ValueError('Observaciones de otra fuente')
        r['p']=pred[k]
    groups=group_by_scene(index.values())
    if len(groups)!=n:
        raise ValueError('Escenas incompletas')
    tags=['combined','dual','prior','noOD','noShaft']
    a=np.zeros((n,1+len(tags)))
    rows=[]
    for i,g in enumerate(groups):
        for r in g.values():
            if r['control'] or r['p'].get('combined') is None:
                continue
            a[i]+=[1.]+[error(r,k) for k in tags]
            rows.append(r)
    if not np.isfinite(a).all():
        raise ValueError('Se requieren las mismas lecturas')
    rng=np.random.default_rng(seed+297)
    weights=rng.multinomial(n,np.full(n,1/n),10000)
    terms=weights@a
    means=terms[:,1:]/terms[:,:1]
    def ci(x):
        return np.quantile(x,[.025,.975]).round(5).tolist()
    def summary(j,k):
        return dict(mean=ci(means[:,j]),deltaVs27=ci(means[:,j]-means[:,0]),
                    over15=sum(error(r,k)>1.5 for r in rows),
                    gain=sum(error(r,k)>=.5>error(r,'combined') for r in rows),
                    loss=sum(error(r,'combined')>=.5>error(r,k) for r in rows))
    ret={k:summary(j,k) for j,k in enumerate(tags)}
    band=[r for r in index.values() if not r['control'] and 1.5<=r['cfg']['t90']<=3.5]
    for k in ['dual','combined']:
        d=[r['p'][k]-r['cfg']['t90'] for r in band if k in r['p']]
        ret[k]['band']=dict(performance(band,k),bias=round(float(np.mean(d)),5))
    ret['reads']=len(rows)
    # ¿El testigo reservado distingue por sí solo un error de medio segundo?
    # No usar esta medición posterior para decidir una admisión.
    def residual(r):
        check=r['p'].get('check')
        return check[2] if check else None
    valid=[r for r in rows if residual(r) is not None]
    wrong=[error(r,'combined')>=.5 for r in valid]
    ret['witnessAUC']=round(float(roc_auc_score(wrong,[residual(r) for r in valid])),5)
    fp=[r for r in index.values() if r['control'] and 'combined' in r['p']]
    ret['falseWithQuieterWitness']=sum(bool(r['p']['check'] and None not in r['p']['check']
                                          and residual(r)<r['p']['check'][0]) for r in fp)
    ret['falseTotal']=len(fp)
    return ret


if __name__=='__main__':
    z,out=map(Path,sys.argv[1:3])
    report={s:study(z,s) for s in ('examen','interferencia','reto')}
    (out/'Precision.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
