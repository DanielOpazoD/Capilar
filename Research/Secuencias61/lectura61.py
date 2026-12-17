"""Decisión a partir de observaciones. Este módulo no importa el generador."""
import json
from pathlib import Path
import numpy as np
import torch
from secuencia61 import load
from red61 import Reader

FAMILIES=('temporal','atencion','optica','conjunto')
def raw(x,weights,device='cpu',batch=64):
    pred=[]
    # El ajuste y la prueba usan el mismo orden de archivos y dos vistas especulares.
    for f in sorted(weights):
        net=load(f,Reader(int(f.stem[3]))).to(device).eval()
        chunks=[]
        with torch.inference_mode():
            for start in range(0,len(x),batch):
                a=torch.as_tensor(x[start:start+batch],device=device)
                score,valid=net(torch.cat((a,a.flip(3))))
                p=score.softmax(1)*valid.sigmoid()[:,None]
                chunks.append(torch.stack(p.chunk(2)).mean(0).cpu().numpy())
        pred.append(np.concatenate(chunks))
        del net
    return np.stack(pred)

def summary(pred):
    # Masa conjunta de T90 dentro de cada ventana de 1 s. La clase sin cruce
    # no recibe un tiempo, ni siquiera al computar el desacuerdo.
    p=pred.astype(float)
    b=np.pad(p.cumsum(2),((0,0),(0,0),(1,0)))
    mass=b[:,:,10:]-b[:,:,:-10]
    best=mass.mean(0).argmax(-1)
    center=.5+.1*best
    sel=np.arange(len(center))
    local=mass[:,sel,best]
    event=p.sum(2)
    sd=(.1*mass.argmax(-1)).std(0)
    peak=local.mean(0)
    confidence=event.mean(0)
    q=peak*np.maximum(0.,confidence-event.std(0))**2/(1.+sd)
    return dict(estimate=center,score=q,window=peak,sd=sd,event=confidence)

def families(p):
    assert len(p)==12
    return {k:summary(p[4*i:4*i+4] if i<3 else p) for i,k in enumerate(FAMILIES)}

def optical(x,q,rest,support):
    def track(frames):
        def contrast(u):
            color=u.mean((-2,-3))
            return np.log((color[...,1]+8.)/(color[...,2]+8.))*100.
        pulp=contrast(frames[...,3:11,3:9,:])
        shaft=contrast(frames[...,17:23,2:10,:])
        return pulp-shaft
    s=track(x)
    base=track(rest)
    start=np.median(s[:,1:7],1)
    end=np.median(s[:,-7:],1)
    gap=start-end
    smooth=s.reshape(len(x),8,8).mean(2)
    changes=np.diff(smooth,axis=1)
    weight=np.median(q,axis=1)
    # Reposo solo como alarma de contradicción, no normaliza T90 ni implica meseta.
    prior=rest[:,17:23,2:10].mean((1,2))
    after=x[:,-7:,17:23,2:10].mean((1,2,3))
    # Un cambio persistente e importante de la falange contradice la identidad de la referencia.
    foreign=(np.abs(np.log((1.+after)/(1.+prior))).max(1)>.06)
    mismatch=(support<.28)|foreign|(np.abs(base-end)>np.maximum(4.,gap*.65))
    ok=(weight>=.32)&(gap>=1.5)&((changes<0).sum(1)>=4)&~mismatch
    return dict(ok=ok,amplitude=gap,support=weight,mismatch=mismatch,
                late=smooth[:,5:7].mean(1)-smooth[:,7])

def choose(one,guard,policy):
    # El umbral fijo se establece antes de abrir los exámenes.
    v=one['estimate']
    return guard['ok']&(v>=5.5)&(v<=9.1)&(one['score']>=policy['threshold'])

def make_event(row,pred,j):
    return dict(at=float(row['at']),onset=float(row['onset']),t90=float(pred['estimate'][j]))
