"""Auditoría del eje temporal y de la salida de los lectores originales."""
from pathlib import Path
import sys
import json

import numpy as np
import torch
from red26 import TIMES,integrate,predict
from entrenar26 import targets
from expertos28 import bundle
from entrenar27 import models
from replicar_final28 import EXAMS
from recuperacion28 import register
from datos28 import TOTAL
from evaluar26 import read,avg,q


def ideal(axis=TIMES):
    x=torch.tensor(axis)
    t=torch.linspace(.80,9.20,841)
    goal=targets(x,t,torch.ones_like(t))
    step=integrate(torch.logit(goal),x)
    d=(step-t).abs().numpy()
    result={}
    for k,a,b in [('below',0.,6.),('slow',6.,7.55),('above',7.55,10.)]:
        error=d[(t>=a)&(t<b)]
        result[k]=dict(n=len(error),max=float(error.max()),mae=avg(error))
    return result


def parts(curves,t):
    # Integrar la probabilidad de seguir esperando. Saldo exacto en ambos
    # lados del T90, con interpolación lineal en el último segmento parcial.
    p=curves[:,:,0]
    a=np.r_[0.,TIMES].astype(float)
    p=np.column_stack([p[:,0],p])
    width=np.diff(a)
    f=np.clip((t[:,None]-a[:-1])/width,0.,1.)
    before=np.sum(width*f*(p[:,:-1]+.5*f*np.diff(p,axis=1)),1)
    full=np.trapezoid(p,a,axis=1)
    return np.column_stack([full-t,t-before,full-before,p[:,-1]])


def compare(h,out):
    torch.set_num_threads(2)
    register()
    z=h.parent/'r27'
    heads={'27':models(z,'x'),'28':bundle(h,'x')}
    groups=[]
    for s in EXAMS:
        rows=read(h/s/'truth.jsonl',TOTAL[s])
        pred=read(h/s/'pred28D.jsonl',TOTAL[s])
        with np.load(h/(s+'.npz')) as data:
            keys=data['keys'].tolist()
            if any(rows[k]['hash']!=digest or pred[k]['hash']!=digest
                   for k,digest in zip(keys,data['hashes'],strict=True)):
                raise ValueError('Archivos cambiados')
            ids=[j for j,k in enumerate(keys) if not rows[k]['control'] and 'clean' in pred[k]]
            t=np.array([rows[keys[j]]['cfg']['t90'] for j in ids])
            x=data['x'][ids]
        cols=[t]
        for name,net in heads.items():
            ts,curves=predict(net,x)
            a=parts(curves,t)
            field='x' if name=='27' else 'joint'
            ref=np.array([pred[keys[j]][field] for j in ids])
            if not np.allclose(ref,ts.mean(0),atol=.0001) or not np.allclose(a[:,0],ref-t,atol=.0001):
                raise ValueError('La descomposición no coincide con el lector')
            cols.append(a)
        groups.append(np.column_stack(cols))
    results={'oracle':ideal()}
    data=np.concatenate(groups)
    for k,a,b in [('short',0.,3.),('medium',3.,6.),('slow',6.,7.55),('allSlow',6.,20.)]:
        rows=data[(data[:,0]>=a)&(data[:,0]<b)]
        results[k]={'n':len(rows)}
        for j,name in [(1,'27'),(5,'28')]:
            e,early,late,last=rows[:,j:j+4].T
            results[k][name]=dict(bias=avg(e),before=avg(early),after=avg(late),end=avg(last),p90end=q(last,.90))
    print(results['oracle'],results['allSlow'],flush=True)
    (out/'Reloj.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    compare(*map(Path,sys.argv[1:3]))
