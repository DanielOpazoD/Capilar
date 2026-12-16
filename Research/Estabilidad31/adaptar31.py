"""Estimación condicional del peso del color tardío sin umbrales sobre el T90 real."""
from functools import lru_cache
import json
from pathlib import Path
import numpy as np
from scipy.special import expit
from scipy.optimize import minimize
from sklearn.ensemble import ExtraTreesRegressor
import joblib
from predecir31 import capture,combine,parameters
from senal30 import AXIS

MODELS=('fijo','tiempos','color','arboles')


def evidence(x,z,short,long,a,c):
    # Entrada por archivo. Ningún identificador, etiqueta ni estado del simulador.
    delta=long-short
    features=[short,long,abs(delta),delta,short*delta,
              a['old']-short,c['old']-long,a['rad30'],c['rad30']]
    for p in (a,c):
        features.extend((p['pareado'][:,0]-p['escala'][:,0],
                         p['pareado'][:,4],p['escala'][:,4]))
    # Los contrastes del mismo instante a 14 y 24 s difieren sólo en la
    # estimación del reposo. Comprobar brillo, color y soporte en la cola.
    for start in (83,89,95):
        early=(AXIS>=.375)&(AXIS<=.875)
        late=(AXIS>=9.)&(AXIS<=12.5)
        for j in (start,start+2):
            q=x[:,:,j]
            v=z[:,:,j]
            shift=v.mean(1)-q.mean(1)
            scale=np.maximum(.025,abs(v[:,early].mean(1)))
            offset=q[:,late].mean(1)
            slope=q[:,(AXIS>=7.)&(AXIS<=8.)].mean(1)-offset
            features.extend((shift,shift/scale,slope/scale,offset/scale,q[:,late].std(1)/scale))
    features.extend((x[:,:,112].mean(1),x[:,:,114].mean(1),x[:,:,115].mean(1)))
    ans=np.column_stack(features).astype(float)
    if not np.isfinite(ans).all():
        raise ValueError('Comprobación cromática no finita')
    return ans


def observe(b,d,x,z,available,all_models=False):
    # La admisión siempre se resuelve antes de considerar la parte larga.
    p=capture(b,d,x,all_models)
    if not p['gate'].any() and not all_models:
        return None
    active=p['gate']
    cfg=parameters(d,31)
    short,sa=combine(p,cfg)
    # La segunda ventana puede producir otro puntaje de señal. Se ignora,
    # ya que únicamente su estimación temporal puede intervenir.
    q=capture(b,d,z,True)
    long,sb=combine(q,cfg)
    fields=evidence(x,z,short,long,p,q)
    return dict(active=active,x=fields,short=short,long=long,sa=sa,sb=sb,old=p['old'],ok=available)


def train(name,x,y):
    if name not in MODELS:
        raise ValueError('Modelo desconocido')
    a,c=x[:,:2].T
    delta=c-a
    if name=='arboles':
        w=np.clip((y-a)*delta/(delta**2+.025),-.5,1.5)
        reg=ExtraTreesRegressor(n_estimators=120,min_samples_leaf=12,max_features=.75,
                                n_jobs=1,random_state=31854)
        reg.fit(x,w,sample_weight=np.clip(abs(delta),.02,2.))
        return name,reg
    k={'fijo':0,'tiempos':15,'color':x.shape[1]}[name]
    mu=x[:,:k].mean(0)
    sd=x[:,:k].std(0).clip(.0001)
    v=np.column_stack([np.ones(len(x)),np.clip((x[:,:k]-mu)/sd,-4.,4.)])
    def loss(beta):
        weight=expit(v@beta)
        e=a+weight*delta-y
        absolute=np.hypot(e,.06)
        failure=expit((absolute-.50)/.13)
        regular=.009*np.dot(beta[1:],beta[1:])
        dv=(1.+.6/.13*failure*(1.-failure))*(e/absolute)*delta*weight*(1.-weight)
        gradient=(v.T@dv)/len(x)
        gradient[1:]+=.018*beta[1:]
        return float((absolute+.60*failure).mean()+regular),gradient
    sol=minimize(loss,np.zeros(k+1),method='L-BFGS-B',jac=True,bounds=[(-6.,6.)]*(k+1))
    if not sol.success:
        raise ValueError(sol.message)
    return name,(mu,sd,sol.x)


def weight(model,x):
    name,obj=model
    if name=='arboles':
        return np.clip(obj.predict(x),0.,1.)
    mu,sd,beta=obj
    return expit(beta[0]+np.clip((x[:,:len(mu)]-mu)/sd,-4.,4.)@beta[1:])


def blend(model,p):
    w=weight(model,p['x'])*p['ok']
    a,c=p['short'],p['long']
    answer=a+w*(c-a)
    if not np.isfinite(answer).all() or ((w<0.)|(w>1.)).any():
        raise ValueError('Combinación no admisible')
    width=(1.-w)*p['sa']+w*p['sb']+.20*abs(c-a)
    return answer,width,w


@lru_cache(maxsize=2)
def load(d):
    return joblib.load(d/'mezcla31.joblib'),json.loads((d/'ajuste31.json').read_text())


def predict(b,d,raw):
    if raw is None:
        return dict(t90_s=None,motivo='Sin seguimiento suficiente en la ventana corta')
    x,z,ok,last,onset,end=raw
    out=dict(t90_s=None,retirada_s=onset,fin_corto_s=last,fin_seguimiento_s=end)
    p=observe(b,d,x[None],z[None],np.array([ok]))
    if p is None:
        return dict(out,motivo='Sin señal según el detector de la ventana corta')
    model,config=load(d)
    t,scale,w=blend(model,p)
    r=float(scale[0]*config['factor'])
    out.update(t90_s=float(t[0]),intervalo_s=[max(0.,float(t[0])-r),float(t[0])+r],
               peso_tardio=float(w[0]),referencia_larga=bool(ok),
               t90_corto_s=float(p['short'][0]),t90_largo_s=float(p['long'][0]) if ok else None,
               motivo='Estimación experimental' if ok else 'Sólo referencia corta disponible')
    return out
