"""Selección acotada a desarrollo. Se conserva la decisión individual de 30."""
import json
import math
from pathlib import Path
import sys
import torch
import numpy as np
from datos31 import material,verify_digest
from predecir31 import capture,combine,time_point


def get(b,d,s):
    if s not in ('elige30','seleccion31','cal30'):
        raise ValueError('No se admite selección con exámenes')
    root=d if s=='seleccion31' else b
    truth,ids,x=material(root,s)
    p=capture(b,d,x)
    rows=[truth[k] for k in ids]
    y=np.array([0. if r['control'] else r['cfg']['t90'] for r in rows])
    groups=np.array([r['group'] for r in rows])
    return p,p['gate']&(y>0.),rows,y,groups


def measures(y,t,paired):
    e=abs(t-y)
    slow=y>=6.
    if not (len(paired) and slow.any() and (~slow).any()):
        raise ValueError('Falta un estrato de desarrollo')
    cost=.5*sum(float(np.mean(e[ix])+np.mean(e[ix]>=.50)) for ix in (slow,~slow))
    cost+=.25*paired.mean()+.10*np.quantile(paired,.95)
    return dict(n=len(y),slow=int(slow.sum()),hits=int((e<.50).sum()),slowHits=int((e[slow]<.50).sum()),
                mae=float(e.mean()),pairs=len(paired),meanDifference=float(paired.mean()),
                q95=float(np.quantile(paired,.95)),loss=float(cost))


def select(b,d):
    p,ok,rows,y,_=get(b,d,'elige30')
    replica,use,copies,_,_=get(b,d,'seleccion31')
    base={r['key']:i for i,r in enumerate(rows) if ok[i]}
    pairs=[(base[r['original']],i) for i,r in enumerate(copies) if use[i] and r['original'] in base]
    first,second=np.asarray(pairs).T
    def metric(a,c):
        return measures(y[ok],a[ok],abs(a[first]-c[second]))
    refs={'old':metric(p['old'],replica['old'])}
    for k in ('testigo','pareado','escala'):
        refs[k]=metric(time_point(p[k],'esperanza'),time_point(replica[k],'esperanza'))
    options=[]
    for method in ('esperanza','mediana','concentracion'):
        for w in (.25,.5,.75,1.):
            spec=dict(method=method,new=w)
            perf=metric(combine(p,spec)[0],combine(replica,spec)[0])
            options.append(dict(**spec,**perf))
    choice=min(options,key=lambda v:v['loss'])
    return dict(ref=refs,options=options,method=choice['method'],new=choice['new'])


def calibrate(b,d,spec):
    p,ok,_,y,g=get(b,d,'cal30')
    t,scale=combine(p,spec)
    ratio=abs(t-y)/scale
    rng=np.random.default_rng(31241)
    values=sorted(float(rng.choice(ratio[ok&(g==i)])) for i in np.unique(g[ok]))
    rank=math.ceil(.90*(len(values)+1))
    if rank>len(values) or len(values)<30:
        raise ValueError('Familias insuficientes')
    return dict(method=spec['method'],new=spec['new'],factor=values[rank-1],
                rank=rank,n=len(values),signals=int(ok.sum()))


def save(path,values):
    with path.open('x') as f:
        print(json.dumps(values,indent=2,allow_nan=False),file=f)


if __name__=='__main__':
    b,d=map(Path,sys.argv[1:3])
    torch.set_num_threads(2)
    verify_digest(b,Path(__file__).resolve().parents[1]/'Ritmo30/congelado30.sha256')
    spec=select(b,d)
    save(d/'seleccion31.json',spec)
    print('Selección',spec['method'],spec['new'],flush=True)
    calibrated=calibrate(b,d,spec)
    save(d/'modelo31.json',calibrated)
    print('Calibración',calibrated)
