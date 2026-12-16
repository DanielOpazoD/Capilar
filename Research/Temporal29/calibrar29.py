"""Calibración por escenas. La inferencia no recibe el T90 real ni los metadatos."""
from pathlib import Path
import sys
import json
import math
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.model_selection import GroupKFold

from banco29 import SETS
from evaluar26 import avg,q,read
from leer29 import READERS,evidence

COLUMNS=('clean','combined','prior','base','par','color','yema','masa','rgb','doble',
         'parVel','colorVel','medianaMasa','medianaRGB','bosque','cola')
OPTIONS=('original','simple','promedio','sinCola','mezcla','pendiente','contrastes','tolerancia')
REPORT=('combined','clean','simple','base','par','color','yema','masa','rgb','doble',
        'bosque','cola','promedio','time29','veto29','strict29','both29')


def features(p,values):
    # Las salidas son tiempos desde la retirada. Si la referencia se recorta
    # se conservan la rama de pulpejo y el respaldo de 28D.
    if values['curvas'].shape!=(2,) or not np.isfinite(values['curvas']).all():
        raise ValueError('Ajuste incompleto')
    if not all(values[k].shape==(3,4) and np.isfinite(values[k]).all() for k in READERS):
        raise ValueError('Evidencia temporal incompleta')
    def mean(k):
        return float(values[k][0,0])
    times=[p['clean'],p['combined'],p['prior'],*[mean(k) for k in READERS],
           *[float(values[k][:,0].mean()) for k in ['par','color']],
           values['masa'][0,1],values['rgb'][0,1],*values['curvas']]
    if p['clipped']:
        times=[p['clean']]*3+[mean('yema')]*(len(times)-3)
    x=np.array(times)
    mid=np.median(x)
    spread=float(np.quantile(x,.85)-np.quantile(x,.15))
    clock=np.mean([a[:,0].std() for k,a in values.items() if k in READERS and (k=='yema' or not p['clipped'])])
    scale=.29+.36*spread+.44*clock
    # El cambio de sesgo es suave y depende de lo observado, nunca de una
    # etiqueta de duración. La corrección está acotada en ambos extremos.
    return x,np.array([1.,np.tanh((mid-4.8)/1.8)]),float(scale)


def pack(records,values):
    ids=list(values)
    a,b,c=zip(*(features(records[k],values[k]) for k in ids),strict=True)
    return ids,np.stack(a),np.stack(b),np.array(c)


def design(g,s):
    if s not in ('orientar','intervalo'):
        raise ValueError('Conjunto fuera del desarrollo')
    pred,values=evidence(g,s,READERS)
    _,n,m=SETS[s]
    truth=read(g/s/'truth.jsonl',n*m)
    if any(pred[k]['hash']!=v['hash'] for k,v in truth.items()):
        raise ValueError('Cambio de etiquetas')
    signals={k:v for k,v in values.items() if not truth[k]['control']}
    ids,x,c,scale=pack(pred,signals)
    y=np.array([truth[k]['cfg']['t90'] for k in ids])
    group=np.array([truth[k]['group'] for k in ids])
    return x,c,scale,y,group


def fixed(name):
    alpha=np.zeros(len(COLUMNS))
    if name=='original':
        alpha[0]=1.
    elif name=='promedio':
        alpha[3:10]=1./7.
    else:
        raise ValueError(name)
    return np.r_[alpha,0.,0.]


def fit(name,x,c,y,groups):
    if name in ('original','promedio'):
        return fixed(name)
    n=x.shape[1]
    # Un control simple sólo recalibra 28D mediante pendiente e intercepto.
    if name=='simple':
        def score(b):
            d=b[0]+x[:,0]*(1.+b[1])-y
            return np.mean(np.hypot(d,.24))+.001*np.dot(b,b)
        res=minimize(score,[0.,0.],bounds=[(-1.,1.),(-.3,.3)])
        if not res.success:
            raise RuntimeError(res.message)
        return np.r_[1.+res.x[1],np.zeros(n-1),res.x[0],0.]
    if name not in OPTIONS:
        raise ValueError(name)
    index=np.unique(groups,return_inverse=True)[1]
    z=np.column_stack([x,c])
    count=np.bincount(index)
    def center(v):
        return v-(np.bincount(index,weights=v)/count)[index]
    within=np.column_stack([center(col) for col in z.T])
    dy=center(y)
    contrast=.42 if name in ('contrastes','tolerancia') else 0.
    proximal=.36 if name=='tolerancia' else 0.
    penalty=np.array([.025]*n+[.04,.05])
    weights=np.where(y>=6.,1.4,1.) if contrast else np.ones(len(y))
    weights/=weights.sum()
    def objective(b):
        e=z@b-y
        err=np.hypot(e,.20)
        pair=within@b-dy
        pair_abs=np.hypot(pair,.28)
        u=np.hypot(e,.025)
        hit=expit((u-.50)/.10)
        loss=weights@(err+contrast*pair_abs+proximal*hit)+(penalty*b)@b
        grad=(z.T@(weights*(e/err+proximal*hit*(1.-hit)*e/(u*.10)))
              +contrast*(within.T@(weights*pair/pair_abs))+2.*penalty*b)
        return loss,grad
    bounds=[(0.,1.)]*n+[(-.38,.38),((0.,0.) if name=='mezcla' else (-.60,.60))]
    if name=='sinCola':
        bounds[n-2:n]=[(0.,0.),(0.,0.)]
    eq=dict(type='eq',fun=lambda b:b[:n].sum()-1.,jac=lambda b:np.r_[np.ones(n),0.,0.])
    result=minimize(objective,fixed('promedio'),jac=True,method='SLSQP',
                    constraints=eq,bounds=bounds,options=dict(maxiter=200,ftol=1.e-10))
    if not result.success:
        raise RuntimeError(result.message)
    return result.x


def predict(x,c,weights):
    return np.maximum(.05,np.column_stack([x,c])@weights)


def metrics(v,y):
    def block(d):
        return dict(n=len(d),hits=int(sum(abs(d)<.5)),mae=avg(abs(d)),bias=avg(d),p90=q(abs(d),.9))
    e=v-y
    return dict(all=block(e),short=block(e[y<6]),slow=block(e[y>=6]),
                six=block(e[(y>=6)&(y<7.55)]),high=block(e[y>=7.55]))


def risk(pred,ref):
    # El umbral sólo evalúa predicciones fuera de pliegue. El término
    # continuo impide premiar que se acumulen tiempos en un único valor.
    def score(mask):
        e=abs(pred[mask]-ref[mask])
        return np.mean(e+.65*(e>=.5))
    return float(.45*score(ref<6)+.35*score((ref>=6)&(ref<7.55))+.20*score(ref>=7.55))


def tune(g):
    x,c,_,y,groups=design(g,'orientar')
    cv={name:np.zeros_like(y) for name in OPTIONS}
    seen=np.zeros(len(y),int)
    for train,val in GroupKFold(n_splits=6).split(x,groups=groups):
        if set(groups[train])&set(groups[val]):
            raise ValueError('Se dividió una familia')
        seen[val]+=1
        for name in OPTIONS:
            b=fit(name,x[train],c[train],y[train],groups[train])
            cv[name][val]=predict(x[val],c[val],b)
    if np.any(seen!=1):
        raise ValueError('Predicciones fuera de grupo incompletas')
    losses={k:risk(v,y) for k,v in cv.items()}
    best=min(losses,key=losses.get)
    print('Selección',best,losses,flush=True)
    info=dict(names=list(COLUMNS),mode=best,n=len(y),groups=len(set(groups)),
              weights=fit(best,x,c,y,groups).tolist(),simple=fit('simple',x,c,y,groups).tolist())
    summary=dict(criterion=losses,selected=best,cv={k:metrics(v,y) for k,v in cv.items()},
                 readers={k:metrics(x[:,j],y) for j,k in enumerate(COLUMNS)})
    with (g/'desarrollo.json').open('x') as f:
        print(json.dumps(summary,indent=2,allow_nan=False),file=f)
    with (g/'selector29.json').open('x') as f:
        print(json.dumps(info,indent=2,allow_nan=False),file=f)


def calibration(g):
    info=json.loads((g/'selector29.json').read_text())
    x,c,scale,y,groups=design(g,'intervalo')
    ratio=np.abs(predict(x,c,info['weights'])-y)/scale
    rng=np.random.default_rng(29377)
    # Una señal escogida al azar por escena y, aparte, el máximo de la familia.
    single,whole=[],[]
    for j in np.unique(groups):
        values=ratio[groups==j]
        single.append(float(rng.choice(values)))
        whole.append(float(max(values)))
    if len(single)<40:
        raise ValueError('Pocas familias de calibración')
    rank=math.ceil(.90*(len(single)+1))
    info.update(nCal=len(single),rank=rank,factor=sorted(single)[rank-1],family=sorted(whole)[rank-1])
    with (g/'modelo29.json').open('x') as f:
        print(json.dumps(info,indent=2,allow_nan=False),file=f)


def apply(p,values,info):
    if 'clean' not in p:
        return
    if info['names']!=list(COLUMNS):
        raise ValueError('Modelo incompatible')
    x,c,scale=features(p,values)
    def one(b):
        return float(predict(x[None],c[None],b)[0])
    value=one(info['weights'])
    p.update({k:float(v) for k,v in zip(COLUMNS[3:],x[3:],strict=True)})
    p.update(simple=one(info['simple']),promedio=one(fixed('promedio')),time29=value,scale29=scale)
    for src,dst in [('guardD','veto29'),('strictD','strict29'),('doubleD','both29')]:
        if src in p:
            p[dst]=value


def interval(p,info,mode='factor'):
    if 'time29' not in p:
        return None,None
    r=p['scale29']*info[mode]
    return max(0.,p['time29']-r),p['time29']+r


def infer(g,s):
    pred,values=evidence(g,s,READERS)
    info=json.loads((g/'modelo29.json').read_text())
    for k,v in values.items():
        apply(pred[k],v,info)
    with (g/s/'pred29.jsonl').open('x') as f:
        for p in pred.values():
            print(json.dumps(p,allow_nan=False),file=f)


if __name__=='__main__':
    from inverso29 import register
    register()
    g=Path(sys.argv[1])
    if sys.argv[2]=='ajustar':
        tune(g)
    elif sys.argv[2]=='intervalo':
        calibration(g)
    elif sys.argv[2]=='predecir':
        for s in sys.argv[3:]:
            infer(g,s)
    else:
        raise ValueError('Operación desconocida')
