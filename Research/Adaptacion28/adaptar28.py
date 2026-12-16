"""Elegir el peso de la falange mediante correspondencia y utilidad estimada."""
import json
from pathlib import Path
import sys
import joblib
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import GroupKFold
from scipy.optimize import minimize
from scipy.special import expit
from datos28 import DEV,features,read_rows
from evaluar26 import performance

# El extremo P sólo recibe redes cuyo campo de color se limita a la yema.
P=('pulp','plain')
S=('joint','x','prior')
INPUT=P+S
TAGS=('combined','pOnly','sOnly','fixed','clockOnly','utilityOnly','adapted')


def vector(p):
    return np.array([p[k] for k in INPUT],dtype=float)


def extras(p):
    a,b,c,d,e=vector(p)
    return np.array([p['sdP'],p['sdS'],p['spread'],abs(a-b),abs(c-d),abs(c-e),
                     abs(a-c),abs(b-d),abs(b-e),abs(e-d),a-c,b-d,a,b,c,d,e])


def data(h,z,s):
    rows=read_rows(h,z,s)
    keys,hashes,x=features(h,s)
    obs=dict(zip(keys,x,strict=True))
    expected=dict(zip(keys,hashes,strict=True))
    for r in rows:
        p=r['p']
        if 'combined' in p:
            if expected[r['key']]!=p['hash']:
                raise ValueError('Identidad de óptica incorrecta')
            r['optics']=obs[r['key']]
        r['bank']=s
    return rows


def robust(x,y,w):
    # Combinar siempre en el intervalo que cubren los lectores. El sesgo
    # global se corrige antes de la mezcla por video.
    def cost(coef):
        delta=x@coef[1:]+coef[0]-y
        return np.average(np.sqrt(delta**2+.18**2),weights=w)+.018*coef[0]**2
    n=x.shape[1]
    fit=minimize(cost,[0.]+[1/n]*n,method='SLSQP',bounds=[(-.35,.35)]+[(0.,1.)]*n,
                 constraints=[dict(type='eq',fun=lambda c:c[1:].sum()-1.)],
                 options={'ftol':1.e-10,'maxiter':400})
    if not fit.success:
        raise RuntimeError(fit.message)
    return fit.x


def mix(x,c):
    return np.maximum(.05,x@c[1:]+c[0])


def arrays(rows):
    p=[r['p'] for r in rows]
    raw=np.stack([vector(v) for v in p])
    context=np.column_stack([np.stack([r['optics'] for r in rows]),np.stack([extras(v) for v in p])])
    clock=np.array([v['clock'] for v in p])
    return raw,context,clock


def fit_experts(x,y,w):
    return [robust(x[:,:2],y,w),robust(x[:,2:],y,w)]


def endpoints(x,arms):
    return mix(x[:,:2],arms[0]),mix(x[:,2:],arms[1])


def forest(context,y,lo,hi,weights):
    delta=hi-lo
    # El objetivo continuo es el punto del segmento más cercano a la referencia.
    ideal=np.clip(np.divide(y-lo,delta,out=np.full(len(y),.5),where=np.abs(delta)>.0001),0.,1.)
    model=ExtraTreesRegressor(n_estimators=200,max_features=.16,min_samples_leaf=14,
                              n_jobs=4,random_state=28217)
    model.fit(context,ideal,sample_weight=weights*np.minimum(np.abs(delta),1.5))
    model.n_jobs=1
    return model


def fit_link(y,lo,hi,w,clock,utility):
    # Ganancia de cada lector evaluada fuera de su grupo, con pendientes
    # no negativas para coincidencia del reloj y utilidad estimada.
    x=np.column_stack([np.ones(len(clock)),clock-.50,utility-.50])
    def loss(b):
        pred=lo+(hi-lo)*expit(x@b)
        return np.average(np.sqrt(.12**2+(pred-y)**2),weights=w)+.000035*(b@b)
    result=minimize(loss,[0.,1.,5.],bounds=[(-3.,3.),(0.,12.),(0.,18.)],method='L-BFGS-B')
    if not result.success:
        raise RuntimeError(result.message)
    return result.x


def fit(h,z,names):
    rows=[r for s in names for r in data(h,z,s) if not r['control'] and 'combined' in r['p']]
    raw,context,clock=arrays(rows)
    y=np.array([r['cfg']['t90'] for r in rows])
    # Igual masa para cada banco. Hermanos de una escena se excluyen juntos.
    banks=np.array([r['bank'] for r in rows])
    w=np.zeros(len(rows))
    for k in names:
        w[banks==k]=1./np.sum(banks==k)
    groups=[r['bank']+'-'+str(r['group']) for r in rows]
    lo,hi,u=[np.zeros(len(rows)) for _ in range(3)]
    for train,val in GroupKFold(5).split(raw,groups=groups):
        pair=fit_experts(raw[train],y[train],w[train])
        lo[val],hi[val]=endpoints(raw[val],pair)
        gate=forest(context[train],y[train],*endpoints(raw[train],pair),w[train])
        u[val]=gate.predict(context[val])
    link=fit_link(y,lo,hi,w,clock,u)
    arms=fit_experts(raw,y,w)
    fixed=robust(raw,y,w)
    lower,upper=endpoints(raw,arms)
    gate=forest(context,y,lower,upper,w)
    params=dict(arms=[v.tolist() for v in arms],fixed=fixed.tolist(),link=link.tolist(),
                rows=len(rows),scenes=len(set(groups)),banks=list(names))
    return gate,params


def estimate(gate,params,rows):
    active=[r for r in rows if 'combined' in r['p']]
    if not active:
        return
    raw,context,clock=arrays(active)
    lo,hi=endpoints(raw,params['arms'])
    fixed=mix(raw,params['fixed'])
    u=gate.predict(context)
    a,b,c=params['link']
    w=expit(a+b*(clock-.5)+c*(u-.5))
    for i,r in enumerate(active):
        p=r['p']
        d=hi[i]-lo[i]
        p.update(pOnly=float(lo[i]),sOnly=float(hi[i]),fixed=float(fixed[i]),
                 weight=float(w[i]),utility=float(u[i]),
                 clockOnly=float(lo[i]+d*clock[i]),utilityOnly=float(lo[i]+d*u[i]),
                 adapted=float(lo[i]+d*w[i]),disagreement=abs(float(d)))


def metrics(rows):
    return {k:performance(rows,k) for k in TAGS}


def show(rows):
    print([(k,v['hits'],v['mae']) for k,v in metrics(rows).items()],flush=True)


def develop(h,z):
    model,params=fit(h,z,DEV)
    print(params,flush=True)
    validation=data(h,z,'ajuste')
    estimate(model,params,validation)
    show(validation)
    for name in ['AA','AB','BA','BB']:
        cases=[r for r in validation if r['variant']==name]
        print(name,np.mean([r['p']['weight'] for r in cases if 'adapted' in r['p']]))
        show(cases)


if __name__=='__main__':
    develop(*map(Path,sys.argv[1:3]))
