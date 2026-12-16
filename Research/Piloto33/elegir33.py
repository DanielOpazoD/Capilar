"""Ajustar en desarrollo y fijar el margen con controles de calibración nuevos."""
import numpy as np
from scipy.optimize import minimize
from hashlib import sha256

from datos33 import DEV,read_bank,arrays,save,metrics
from inferir33 import weights
from red33 import ARMS,SEEDS
from dilatar33 import EXTRA,NAME
from datos33 import confirm
from series33 import ROOT
from decidir33 import design,apply,evidence


def solve(x,t,w):
    # Pérdida robusta y recompensa suave en torno al objetivo de medio segundo.
    n=x.shape[1]
    def loss(a):
        err=x@a-t
        return np.average(np.sqrt(err**2+.07)-.18*np.exp(-.5*(err/.39)**2),weights=w)+.007*(a@a)
    r=minimize(loss,np.ones(n)/n,method='SLSQP',bounds=[(0.,1.)]*n,
               constraints=[dict(type='eq',fun=lambda z:z.sum()-1.)],tol=1.e-9)
    if not r.success:
        raise ValueError(r.message)
    a=np.round(r.x,6)
    return (a/a.sum()).tolist()


def fit():
    rows=[r for b in DEV for r in read_bank(b) if not r['reason'] and not r['rep']]
    prior,keep,score,info,pred,T=arrays(rows)
    valid=keep&(T>0)
    # 4/5 de influencia para las dos colecciones con localización anatómica actual.
    strata=np.array([r['bank'] for r in rows])
    w=np.zeros(len(rows))
    for name,weight in [('elige',.60),('desarrollo',.20),('elige30',.20)]:
        group=valid&(strata==name)
        w[group]=weight/group.sum()
    x=design(prior,pred)
    strength,spread,_=evidence(score,pred)
    a=solve(x[valid],T[valid],w[valid])
    policy=dict(arms=['previo',*ARMS,'extra'],weights=a,hashes={k:weights(k) for k in ARMS},
                extra=sha256(b''.join((ROOT/f'{NAME}-{k}.pt').read_bytes() for k in EXTRA)).hexdigest(),
                seeds=list(SEEDS),extended=list(EXTRA),cut=4.,floor=-1.,spread=.85)
    out={}
    for name in ('elige','desarrollo','elige30'):
        m=strata==name
        stats=out[name]={}
        print(name,'señal mínima,mediana,máxima en rechazos y controles')
        for idx in [m&~keep&(T>0),m&(T==0)]:
            print(len(strength[idx]),np.quantile(strength[idx],[0,.5,1]).round(2))
        cols=np.column_stack([x,x@a])
        for j,arm in enumerate(policy['arms']+['mezcla']):
            value=metrics(np.where(keep[m],cols[m,j],np.nan),T[m])
            stats[arm]=value
            print(arm,value['hits'],round(value['mae'],3),value['fp'])
    # Proteger el rescate de los controles que ya alcanzan una puntuación alta,
    # también en los bancos antiguos aunque allí no se autoricen nuevas cifras.
    policy['cut']=max(policy['cut'],float(strength[(T==0)&~keep].max())+.45)
    return policy,out


def calibrate(p):
    rows=[r for r in read_bank('calibra') if not r['reason']]
    args=arrays(rows)
    s=evidence(args[2],args[4])[0]
    T=args[-1]
    p['cut']=max(p['cut'],float(s[(T==0)&~args[1]].max())+.45)
    pred,extra,scale=apply(*args[:-1],p)
    extra=confirm(rows,extra)
    keep=args[1]
    # Una sola maniobra preespecificada por familia, sin elegir por error o duración.
    use=np.array([r['kind']=='t'+str(r['group']%6) for r in rows])&(keep|extra)
    scores=abs(pred-T)[use]/scale[use]
    k=int(np.ceil(.90*(len(scores)+1)))
    if k>len(scores):
        raise ValueError('Calibración incompleta')
    p['factor']=float(np.sort(scores)[k-1])
    p['families']=len(scores)
    return dict(base=metrics(np.where(keep,pred,np.nan),T),extra=metrics(np.where(extra,pred,np.nan),T))


if __name__=='__main__':
    import sys
    p,dev=fit()
    print('desarrollo',p['weights'],p['cut'])
    if '--cerrar' in sys.argv:
        cal=calibrate(p)
        print('calibración',cal,p['cut'],p['factor'],p['families'])
        save(ROOT/'politica33.json',p)
        save(ROOT/'desarrollo.json',dict(selection=dev,calibration=cal))
