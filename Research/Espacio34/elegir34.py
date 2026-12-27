"""Elegir el reloj solo con familias de desarrollo y congelar antes del examen."""
from hashlib import sha256
from pathlib import Path
import numpy as np
from scipy.optimize import minimize

from red34 import ARMS
from datos34 import ROOT,DEV,gather,arrays,save
from decidir34 import design,blend,features,eligible,predict
from predecir34 import weights


def fit(y,t,banks,variant):
    z,b=design(y,variant)
    n,m=b.shape[1],y.shape[1]
    blocks={'elige':.30,'seleccion':.45,'desarrollo':.15,'ajuste':.10,'elige30':1.}
    w=np.zeros(len(t))
    for name in set(banks):
        mask=banks==name
        w[mask]=blocks[name]/mask.sum()
    w/=w.sum()
    def loss(v):
        a=v[:n*m].reshape(n,m)
        c=v[n*m:]
        err=(z*a[None]).sum((1,2))+b@c-t
        base=np.sqrt(err**2+.08)
        soft=np.exp(-.5*(err/.39)**2)
        da=np.diff(a,axis=0)
        penalty=.009*(a*a).sum()+.028*(da*da).sum()+.043*(c*c).sum()
        value=w@(base-.19*soft)+penalty
        der=w*(err/base+.19*soft*err/.39**2)
        grad=(z*der[:,None,None]).sum(0)+.018*a
        grad[1:]+=.056*da
        grad[:-1]-=.056*da
        return value,np.r_[grad.ravel(),b.T@der+.086*c]
    coeff=np.r_[np.ones(n*m)/m,np.zeros(n)]
    lim=.0 if variant=='simple' else .35
    ans=minimize(loss,coeff,method='SLSQP',jac=True,tol=1.e-9,
                 constraints=[dict(type='eq',fun=lambda v:v[:n*m].reshape(n,m).sum(1)-1.)],
                 bounds=[(0.,1.)]*(n*m)+[(-lim,lim)]*n)
    if not ans.success:
        raise RuntimeError(ans.message)
    return dict(variant=variant,weights=ans.x[:n*m].reshape(n,m).tolist(),offset=ans.x[n*m:].tolist())


def describe(y,t):
    e=abs(y-t)
    return dict(n=len(e),mae=float(e.mean()),hits=int(sum(e<.50)),accuracy=float((e<.50).mean()))


def choose(rows,historical):
    # Las repeticiones de sensor no cuentan en el ajuste.
    sub=[r for r in rows if (r['bank']=='elige30')==historical and r['q']['admit'] and r['T']]
    q,x,t=arrays(sub)
    y=features(q,x)[0]
    which=np.array([r['bank'] for r in sub])
    groups=np.array([int(sha256(f"{r['bank']}/{r['group']}".encode()).hexdigest()[:8],16)%5 for r in sub])
    old=0 if historical else 1
    from confianza34 import train,weight,inputs
    optical=inputs(q,x)
    adapt=np.empty(len(t))
    out={'previo':y[:,old]}
    for option in ('simple','suave'):
        a=np.empty(len(t))
        for fold in range(5):
            other=groups!=fold
            solution=fit(y[other],t[other],which[other],option)
            a[~other]=blend(y[~other],solution)
            if option=='simple' and not historical:
                aux=train(optical[other],y[other,old],blend(y[other],solution),t[other])
                w=weight(optical[~other],aux)
                adapt[~other]=y[~other,old]+w*(a[~other]-y[~other,old])
        out[option]=a
    if not historical:
        out['adaptable']=adapt
    stats={k:describe(v,t) for k,v in out.items()}
    bybank={str(h):{k:describe(v[which==h],t[which==h]) for k,v in out.items()} for h in sorted(set(which))}
    # Exigir mejora conjunta fuera del ajuste. Si no, preservar el lector ya disponible.
    valid=[k for k,v in stats.items() if v['mae']<=stats['previo']['mae'] and v['hits']>=stats['previo']['hits']]
    pick=min(valid,key=lambda k:stats[k]['mae']-.48*stats[k]['accuracy'])
    if pick=='previo':
        final=dict(variant='simple',weights=[np.eye(y.shape[1])[old].tolist()],offset=[0.])
    else:
        final=fit(y,t,which,'simple' if pick=='adaptable' else pick)
        if pick=='adaptable':
            final['adaptive']=train(optical,y[:,old],blend(y,final),t)
    print('histórico' if historical else 'actual',pick,stats,flush=True)
    return final,dict(oof=stats,selected=pick,bybank=bybank)


def gate(rows,p,field,renewed):
    q,x,t=arrays(rows)
    _,proof,sd,_=features(q,x)
    mask=eligible(q,sd,renewed)
    negatives=mask&(t==0.)
    p[field]=max(p[field],float(proof[negatives].max(initial=-100.))+.55)
    result=predict(q,x,p,renewed=renewed)
    add=result['added']
    return dict(considered=int(mask.sum()),controls=int(negatives.sum()),fp=int((add&(t==0.)).sum()),
                added=int(add.sum()),hits=int((add&(abs(t-result['value'])<.5)).sum()))


def select():
    rows=[r for name in DEV for r in gather(name) if not r['reason'] and not r['rep']]
    clock,current=choose(rows,False)
    archived,previous=choose(rows,True)
    p=dict(adaptive=clock.pop('adaptive',None),clock=clock,historical=archived,arms=list(ARMS),
           weights={k:weights(k) for k in ARMS},threshold=3.6,edgeCut=4.3,contour=True)
    extra=gate([r for r in rows if r['bank']!='elige30'],p,'threshold',False)
    print('rescate en desarrollo',extra,flush=True)
    save(ROOT/'preliminar.json',p)
    save(ROOT/'seleccion.json',dict(current=current,historical=previous,extra=extra))


if __name__=='__main__':
    select()
