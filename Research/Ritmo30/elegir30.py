"""Elegir por familias sobre desarrollo y calibrar sin consultar los exámenes."""
from pathlib import Path
import json
import math
import sys
import numpy as np
import torch
from scipy.optimize import minimize
from sklearn.model_selection import GroupKFold
from evaluar26 import read
from predecir30 import inputs,point
from senal30 import length
from red30 import KINDS

OPTIONS=('media','mediana','area','modo','lineal','convexa','fisica','plantilla','bosque')
GATES=('redes','cuartil','redes y bosque','cuartil y bosque','redes y testigo','ritmo','bosque','contraste')


def dataset(b,s):
    if s not in ('elige30','cal30'):
        raise ValueError('Banco fuera de desarrollo')
    keys,hashes,x,scores,w=inputs(b,s)
    original=read(b/s/'truth.jsonl',length(s))
    if any(original[k]['hash']!=h for k,h in zip(keys,hashes,strict=True)):
        raise ValueError('Señal sin correspondencia')
    y=np.array([original[k]['cfg']['t90'] if not original[k]['control'] else 0. for k in keys])
    groups=np.array([original[k]['group'] for k in keys])
    return keys,x,scores,w,y,groups


def fit(name,x,y):
    weights=np.zeros(x.shape[1]+1)
    n=4*len(KINDS)
    if name in OPTIONS[:4]:
        idx={'media':0,'mediana':2,'area':1,'modo':3}[name]
        weights[idx:n:4]=1./len(KINDS)
    elif name in ('bosque','plantilla'):
        weights[n+int(name=='plantilla')]=1.
    elif name in ('lineal','convexa','fisica'):
        limit=n if name!='fisica' else x.shape[1]
        inputs=np.column_stack([x[:,:limit],np.ones(len(x))])
        def risk(beta):
            errors=inputs@beta-y
            q=np.hypot(errors,.28)
            return q.mean()+.028*beta@beta,inputs.T@(errors/q)/len(errors)+.056*beta
        start=np.r_[np.full(limit,1./limit),0.]
        constraints=[] if name=='lineal' else [dict(type='eq',fun=lambda v:v[:-1].sum()-1.)]
        opt=minimize(risk,start,jac=True,bounds=[(0.,1.)]*limit+[(-.65,.65)],
                     method='SLSQP',constraints=constraints,options=dict(ftol=1.e-10,maxiter=300))
        if not opt.success:
            raise ValueError('Fallo al estimar los pesos')
        weights[:limit]=opt.x[:-1]
        weights[-1]=opt.x[-1]
    else:
        raise ValueError(name)
    return weights


def metrics(t,y):
    e=abs(t-y)
    cost=np.mean([np.mean(e[idx]+.65*(e[idx]>=.50)) for idx in (y<6,y>=6)])
    return dict(loss=float(cost),n=len(y),mae=float(e.mean()),hits=int((e<.50).sum()),
                slow=int(((e<.5)&(y>=6)).sum()))


def choose(b):
    keys,x,gates,_,y,groups=dataset(b,'elige30')
    keep=y>0
    pred={key:np.zeros_like(y) for key in OPTIONS}
    sensitivity=np.zeros((len(GATES),3))
    seen=np.zeros(len(y),int)
    for a,v in GroupKFold(n_splits=6).split(x,groups=groups):
        if set(groups[a])&set(groups[v]):
            raise ValueError('Se dividió una escena')
        seen[v]+=1
        train=a[keep[a]]
        for key in OPTIONS:
            pred[key][v]=point(x[v],fit(key,x[train],y[train]))
        cuts=np.quantile(gates[a[~keep[a]]],[1.,.99,.97],axis=0,method='higher')
        sensitivity+=np.sum(gates[v[keep[v]],None,:]>cuts[None],axis=0).T
    if not (seen==1).all():
        raise ValueError('Validación cruzada incompleta')
    detail={k:metrics(z[keep],y[keep]) for k,z in pred.items()}
    sens=sensitivity/keep.sum()
    best=min(detail,key=lambda k:detail[k]['loss'])
    gate=int(np.argmax(sens@np.array([.50,.35,.15])))
    weights=fit(best,x[keep],y[keep])
    report=dict(cv=detail,sens=dict(zip(GATES,sens.tolist(),strict=True)),
                chosen=best,detector=gate,gate=GATES[gate],weights=weights.tolist())
    print('Selección',best,GATES[gate],detail[best],flush=True)
    return report


def calibrate(b,model):
    keys,x,gates,w,y,groups=dataset(b,'cal30')
    score=gates[:,model['detector']]
    controls=y==0
    # Tratar una abstención por geometría como ausencia de cifra. El corte
    # se determina sólo sobre los controles con observaciones utilizables.
    ids=np.unique(groups[controls])
    maxima=[max(score[controls&(groups==g)]) for g in ids]
    cut=max(maxima)
    relaxed=float(np.quantile(score[controls],.99,method='higher'))
    t=point(x,model['weights'])
    values=abs(t-y)/w
    admits=(score>cut)&(y>0)
    # Una señal admitida por familia, seleccionada con semilla fija.
    rng=np.random.default_rng(30291)
    ratios=[float(rng.choice(values[admits&(groups==g)])) for g in np.unique(groups[admits])]
    rank=math.ceil(.90*(len(ratios)+1))
    if rank>len(ratios) or len(ratios)<20:
        raise ValueError('No hay familias suficientes para calibrar')
    print('Calibración',cut,relaxed,len(maxima),len(ratios),int(admits.sum()),flush=True)
    return dict(chosen=model['chosen'],detector=model['detector'],weights=model['weights'],
                cut=float(cut),relaxed=relaxed,factor=sorted(ratios)[rank-1],rank=rank,
                controls=int(controls.sum()),families=len(maxima),calibrated=len(ratios),signals=int(admits.sum()))


def save(path,obj):
    with path.open('x') as f:
        print(json.dumps(obj,allow_nan=False,ensure_ascii=False,indent=2),file=f)


if __name__=='__main__':
    torch.set_num_threads(2)
    b=Path(sys.argv[1])
    if sys.argv[2]=='elegir':
        save(b/'seleccion30.json',choose(b))
    elif sys.argv[2]=='calibrar':
        save(b/'modelo30.json',calibrate(b,json.loads((b/'seleccion30.json').read_text())))
    else:
        raise ValueError('Modo desconocido')
