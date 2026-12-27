"""Selector final. La concordancia de luz y el peso que se le da son dos magnitudes distintas."""
from pathlib import Path
import math
import sys
import json
import joblib
import torch
import numpy as np
from sklearn.model_selection import GroupKFold
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score,brier_score_loss
from scipy.special import expit
from scipy.optimize import minimize
from banco28 import PAIRS
from datos28 import DEV
from adaptar28 import data,arrays,endpoints,fit_experts,robust,forest,mix,metrics
from relojes28 import attach


def observed(h,z,s):
    rows=data(h,z,s)
    attach(h,s,rows)
    return rows


def relation(clocks,prior):
    a,da,pa,b,db,pb=clocks.T
    d=np.abs(a-b)
    return np.column_stack([prior,d,d/(.4+a+b),d/(.4+da+db),abs(pa-pb),np.minimum(pa,pb),
                            da+db,abs(da-db),np.minimum(a,b),np.maximum(a,b)])


def classifier(x,y):
    return make_pipeline(StandardScaler(),LogisticRegression(alpha=20.,max_iter=1000)).fit(x,y)


def calibrate(rows):
    rows=[r for r in rows if 'light' in r and r['variant'] in PAIRS]
    p=np.array([r['p']['clock'] for r in rows])
    y=np.array([r['variant'][0]==r['variant'][1] for r in rows])
    x=relation(np.stack([r['light'] for r in rows]),p)
    groups=[r['group'] for r in rows]
    calibrated=np.zeros(len(x))
    for train,val in GroupKFold(5).split(x,groups=groups):
        calibrated[val]=classifier(x[train],y[train]).predict_proba(x[val])[:,1]
    print('Contraste sin y con relojes auxiliares',len(p),
          [(roc_auc_score(y,v),brier_score_loss(y,v)) for v in (p,calibrated)],flush=True)
    return classifier(x,y),{r['key']:float(k) for r,k in zip(rows,calibrated,strict=True)}


def link_features(lo,hi,utility,shared,light,raw,sd):
    # Si la lectura de falange sigue su propia luz mientras la yema difiere,
    # hay riesgo de confundir la desaparición de ese foco con la perfusión.
    a,da,pa,b,db,pb=light.T
    gap=abs(hi-lo)
    pull=(abs(hi-b)-abs(lo-b))/(.5+db+gap)
    reliability=(sd[:,0]-sd[:,1])/(.2+sd[:,0]+sd[:,1])
    # ¿La rama que usa referencias se aleja del reloj del destello local?
    tip=(abs(hi-a)-abs(lo-a))/(.5+da+gap)
    return np.column_stack([np.ones(len(lo)),shared-.5,utility-.5,
                            (1.-shared)*pull,reliability,(1.-shared)*tip,
                            np.minimum(gap,2.),pa+pb-1.,np.abs(raw[:,0]-raw[:,1])-
                            np.abs(raw[:,2]-raw[:,4])])


def learn_link(x,y,lo,hi,w):
    def objective(c):
        value=lo+(hi-lo)*expit(x@c)
        err=value-y
        return np.average(np.sqrt(err*err+.16**2),weights=w)+.00012*(c@c)
    fit=minimize(objective,[0.,2.,3.,0.,0.,0.,0.,0.,0.],method='L-BFGS-B',
                 bounds=[(-3.,3.),(0.,12.),(0.,16.),(0.,6.),(0.,6.)]+[(-4.,4.)]*4)
    if not fit.success:
        raise ValueError(fit.message)
    return fit.x


def stack(rows):
    x,c,clock=arrays(rows)
    light=np.stack([r['light'] for r in rows])
    sd=np.array([[r['p']['sdP'],r['p']['sdS']] for r in rows])
    return x,c,clock,light,sd


def fit(h,z):
    tune=observed(h,z,'ajuste')
    align,cv=calibrate(tune)
    names=(*DEV,'ajuste')
    rows=[r for r in sum([observed(h,z,s) for s in DEV],[])+tune if not r['control'] and 'combined' in r['p']]
    x,c,clock,light,sd=stack(rows)
    y=np.array([r['cfg']['t90'] for r in rows])
    ids=[r['bank']+'-'+str(r['group']) for r in rows]
    media=np.array([r['bank'] for r in rows])
    w=np.zeros(len(rows))
    for k in names:
        w[media==k]=1./np.sum(media==k)
    shared=align.predict_proba(relation(light,clock))[:,1]
    for i,r in enumerate(rows):
        if r['key'] in cv:
            shared[i]=cv[r['key']]
    lo,hi,u=[np.zeros(len(rows)) for _ in range(3)]
    for tr,va in GroupKFold(5).split(x,groups=ids):
        pair=fit_experts(x[tr],y[tr],w[tr])
        lo[va],hi[va]=endpoints(x[va],pair)
        gate=forest(c[tr],y[tr],*endpoints(x[tr],pair),w[tr])
        u[va]=gate.predict(c[va])
    m=link_features(lo,hi,u,shared,light,x,sd)
    link=learn_link(m,y,lo,hi,w)
    arms=fit_experts(x,y,w)
    gate=forest(c,y,*endpoints(x,arms),w)
    params=dict(arms=[a.tolist() for a in arms],fixed=robust(x,y,w).tolist(),
                link=link.tolist(),n=len(rows),groups=len(set(ids)),sources=list(names))
    print(params,flush=True)
    return (align,gate),params


def score(models,params,rows):
    use=[r for r in rows if 'clock' in r['p']]
    if not use:
        return
    align,gate=models
    light=np.stack([r['light'] for r in use])
    ll=relation(light,np.array([r['p']['clock'] for r in use]))
    for r,a,v in zip(use,light,align.predict_proba(ll)[:,1],strict=True):
        r['p'].update(shared=float(v),timeTip=float(a[0]),timeShaft=float(a[3]),
                      strengthTip=float(a[2]),strengthShaft=float(a[5]))
    active=[r for r in use if 'combined' in r['p']]
    if not active:
        return
    x,c,clock,light,sd=stack(active)
    shared=np.array([r['p']['shared'] for r in active])
    lo,hi=endpoints(x,params['arms'])
    fixed=mix(x,params['fixed'])
    utility=gate.predict(c)
    design=link_features(lo,hi,utility,shared,light,x,sd)
    weights=expit(design@params['link'])
    for i,r in enumerate(active):
        p=r['p']
        d=hi[i]-lo[i]
        w=float(weights[i])
        p.update(weight=w,pOnly=float(lo[i]),sOnly=float(hi[i]),fixed=float(fixed[i]),
                 clockOnly=float(lo[i]+d*shared[i]),utilityOnly=float(lo[i]+d*utility[i]),
                 adapted=float(lo[i]+d*w),disagreement=abs(float(d)),utility=float(utility[i]),
                 scale28=float(.30+.25*abs(d)+.35*((1-w)*sd[i,0]+w*sd[i,1])))


def bounds(p,params):
    if 'adapted' not in p:
        return None,None
    r=params['factor']*p['scale28']
    return max(0.,p['adapted']-r),p['adapted']+r


def train(h,z):
    models,params=fit(h,z)
    rows=observed(h,z,'escala')
    score(models,params,rows)
    scaled=sorted(abs(r['p']['adapted']-r['cfg']['t90'])/r['p']['scale28'] for r in rows
                  if not r['control'] and 'adapted' in r['p'])
    if len(scaled)<100:
        raise ValueError('Menos de cien lecturas en la calibración')
    rank=math.ceil(.90*(1+len(scaled)))
    params.update(factor=scaled[rank-1],rank=rank,nCal=len(scaled))
    with (h/'modelo.json').open('x') as f:
        json.dump(params,f,indent=2,allow_nan=False)
        f.write('\n')
    with (h/'selector.joblib').open('xb') as f:
        joblib.dump(models,f)


if __name__=='__main__':
    torch.set_num_threads(3)
    train(Path(sys.argv[1]),Path(sys.argv[2]))
