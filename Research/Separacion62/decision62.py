"""Dos preguntas distintas. ¿Ocurrió la recuperación? ¿Se puede fechar con precisión?"""
import numpy as np
from lectura61 import summary,make_event
from resolver61 import allow

def estimate(raw):
    p=raw['p']
    q=summary(p)
    # Mediana local, interpolada en la ventana modal. Evita un salto de 0,1 s al cruzar de bin.
    centers=.05+.10*np.arange(100)
    local=p.astype(float).mean(0)*(np.abs(centers[None]-q['estimate'][:,None])<.85)
    c=np.cumsum(local,1)
    h=c[:,-1]*.5
    i=(c>=h[:,None]).argmax(1)
    j=np.arange(len(i))
    part=(c[j,i]-h)/np.maximum(1.e-10,local[j,i])
    q['estimate']=(i+1.-part)*.1
    # Corroboración por el déficit residual estimado, sin usar el reposo para reescalar.
    v=raw['d'].astype(float)
    late=v[:,:,-5:].mean(2)
    q['late']=late.mean(0)
    q['upper']=q['late']+late.std(0)
    q['initial']=v[:,:,2:8].mean((0,2))
    q['noise']=np.abs(np.diff(v.mean(0),n=2,axis=1)[:,-14:]).mean(1)
    q['peak']=q['score'].copy()
    q['concordant']=q['peak']*np.clip((.12-q['upper'])/.06,0.,1.)/(1.+8.*q['noise'])
    return q

def accept(pred,g,policy):
    t=pred['estimate']
    return (g['ok']&(t>=5.5)&(t<=9.1)&(pred['initial']>.25)&(pred['upper']<.10)
           &(pred[policy['rule']]>=policy['threshold']))

def apply(rows,z,prior,pred,g,policy):
    out=list(prior)
    good=accept(pred,g,policy)
    for j,i in enumerate(z['index']):
        r=rows[i]
        if good[j] and not prior[i] and allow(r['why']):
            e=make_event(r,pred,j)
            if 0<e['t90']<=e['at']-e['onset']<=10.:out[i]=e
    return out
