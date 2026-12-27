"""Inferencia a partir de la serie registrada. Sin datos del generador ni duración verdadera."""
import numpy as np
import torch
from campos35 import AXIS
from optica35 import encode
import causal36
import red36


def last(y,w):
    return (w*y).sum(1)/w.sum(1).clip(1.)


def pref(z,m):
    values=[]
    for seed in red36.SEEDS:
        model,mu,sd=red36.network(seed)
        inp=((torch.from_numpy(z)-mu)/sd).clamp(-6.,6.)*torch.from_numpy(m)[:,:,None]
        logit,logd,state,g=model(inp,torch.from_numpy(m))
        prob=logit.softmax(1).numpy()
        a=AXIS[:prob.shape[1]]
        mean=prob@a
        vals=np.cumsum(prob,1)
        med=np.array([np.interp(.5,r,a)-.1 for r in vals])
        center=.5*mean+.5*med
        std=np.sqrt((prob*(a-center[:,None])**2).sum(1))
        mass=(prob*(abs(a-center[:,None])<.5)).sum(1)
        horizon=(AXIS*m).max(1)
        future=(prob*(a>horizon[:,None])).sum(1)
        end=m*(AXIS>horizon[:,None]-.59)
        remain=last(logd.exp().numpy(),end)
        p=last(state.sigmoid().numpy(),end)
        values.append(np.column_stack([center,std,mass,future,remain,p,g.numpy()]))
    return np.stack(values,2)


@torch.inference_mode()
def score(x):
    m=x[:,:,-1].copy()
    end=(m*AXIS).max(1)
    earlier=x.copy()
    earlier[:,:,-1]*=AXIS<=np.maximum(end-.78,1.45)[:,None]
    late=m*(AXIS>(end-.61)[:,None])
    z,d=encode(x,diagnostics=True)
    now=pref(z,m)
    old=pref(encode(earlier),earlier[:,:,-1].copy())
    a=now.mean(2)
    out={k:a[:,i] for i,k in enumerate(('time','std','mass','future','rem','still','signal','passed','steady'))}
    out.update(end=end,old=old[:,0].mean(1),spread=now[:,0].std(1),low=now[:,6].min(1))
    early=m*((AXIS>=.5)&(AXIS<1.65))
    body=m*((AXIS>=.5)&(AXIS<=10.))
    for key in ('glare','support','color','tissue','residual'):
        out[key]=last(d[key],early)
        out[key+'Body']=last(d[key],body)
    # Rama de historia. Los pesos temporales solo miran hacia atrás después del registro.
    z=torch.from_numpy(causal36.features(x))
    outputs=[]
    for s in causal36.SEEDS:
        model,mu,sd=causal36.model(s)
        inp=((z-mu)/sd).clamp(-6.,6.)*torch.from_numpy(m)[:,:,None]
        values=model(inp)
        outputs.append(np.stack([v.numpy() for v in values],2))
    result=np.stack(outputs,3)
    for i,name in enumerate(('witness','crossed','plateau','history','debt')):
        out[name]=last(result[:,:,i].mean(2),late)
    out['historySpread']=last(result[:,:,3].std(2),late)
    if not all(np.isfinite(v).all() for v in out.values()):
        raise ValueError('Lectura no finita')
    return out
