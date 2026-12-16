"""Filtro experimental posterior. Predicción con un solo video y sin etiquetas."""
from hashlib import sha256
import json
import numpy as np
from campos35 import AXIS,ROOT
from optica35 import corrected,R2
from arboles35 import predict

FILE=ROOT/'tinte.npz'
POLICY=ROOT/'tinte.json'


def features(x):
    raw,valid,_,_,_,_,_,light,base=corrected(x,21.3)
    # Exceso RGB en unidades aproximadamente lineales tras compensar la cámara.
    ref=np.exp(2.2*base)
    delta=np.exp(2.2*(base+light).clip(-4.,.1))-ref
    visible=raw[:,:,:50].max(-1)<np.log(.94)
    values=[]
    for slot in (slice(0,25),slice(25,50)):
        r,g,b=np.moveaxis(delta[:,:,slot],3,0)
        w=visible[:,:,slot].astype('f')
        core=np.exp(-1.7*R2[slot])
        def mean(a,u=w):
            return (a*u).sum(2,keepdims=True)/u.sum(2,keepdims=True).clip(.01)
        dr=r-mean(r)
        var=mean(dr*dr)
        blocks=[mean(r),np.sqrt(var),w.mean(2,keepdims=True)]
        rem=[]
        for j,c in [(1,g),(2,b)]:
            # Ajuste espacial por fotograma. Cuando varía poco el brillo se
            # regulariza la pendiente hacia el caso de una fuente neutra.
            slope=((mean(dr*(c-mean(c)))+.00012)/(var+.00012)).clip(.35,2.)
            intercept=c-slope*r
            rel=intercept/ref[:,:,slot,j].clip(.032)
            v=mean(intercept)
            scatter=np.sqrt(mean((intercept-v)**2))
            blocks.extend([slope,v,scatter,mean(rel),mean(rel,w*core),mean(rel,w*(1.-core)),
                           mean((c-r)/ref[:,:,slot,j].clip(.032)),mean(c)/(mean(r)+.09).clip(.02)])
            rem.append(rel)
        blocks.extend([mean(np.minimum(*rem)),mean(abs(rem[0]-rem[1])),
                       mean(((rem[0]>.02)&(rem[1]>.02)).astype('f'))])
        values.append(np.concatenate(blocks,2))
    sig=np.concatenate([*values,abs(values[0]-values[1])],2)
    out=[]
    for a,b in ((.50,1.65),(1.65,4.),(4.,8.),(8.,12.)):
        mask=valid*((AXIS>=a)&(AXIS<b))[None,:,None]
        n=mask.sum(1).clip(1.)
        center=(sig*mask).sum(1)/n
        out.extend([center,np.sqrt((((sig-center[:,None])**2)*mask).sum(1)/n)])
    z=np.concatenate(out,1).astype('f')
    if not np.isfinite(z).all():
        raise ValueError('Datos ópticos no finitos')
    return z


def policy():
    p=json.loads(POLICY.read_text())
    if p['hash']!=sha256(FILE.read_bytes()).hexdigest():
        raise ValueError('Filtro de color incompatible')
    return p


def reject(x,stats):
    p=policy()
    light=(stats[:,0]>.028)|(stats[:,1]>.025)
    score=predict(features(x),FILE)
    return light&(score<p['floor']),score
