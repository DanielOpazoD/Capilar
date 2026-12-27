"""Acuerdo temporal y evidencia óptica sostenida. Se usa el reposo solo para rechazar contradicciones."""
import numpy as np
from pixeles61 import CLOCK
from decision62 import estimate
from evidencia63 import maps,core,optical,observability
from inferir62 import old
from lectura61 import make_event

def contrast(x):
    def color(a):
        v=a.mean(axis=(-2,-3))
        return 100.*np.log((v[...,1]+8.)/(v[...,2]+8.))
    return color(x[...,3:11,3:9,:])-color(x[...,17:23,2:10,:])

def corroboration(z,m,v,t):
    # Ventanas completas de 1,05 s. Para evitar seleccionar un fotograma favorable se exige
    # persistencia simultánea en la medición global y la local, con poca luz especular.
    s=v['signal']
    c=contrast(z['x'])-contrast(z['rest'])[:,None]
    local=np.median(s[:,1:6],1)
    central=np.median(c[:,1:6],1)
    div=np.maximum(local,1.)[:,None]
    dev=np.maximum(central,1.)[:,None]
    err=np.maximum(abs(s)/div,abs(c)/dev)
    unblocked=(v['free']>=6)&(v['saturated']<=2)&(z['q']>=.25)
    ok=(local>=1.5)&(central>=1.5)&(z['support']>=.28)&(z['qr']>=.28)&(np.median(z['q'],1)>=.32)
    def windows(a):return np.lib.stride_tricks.sliding_window_view(a,8,axis=1)
    valid=(CLOCK[None,:-7]>=t[:,None]+.25)&(CLOCK[None,:-7]<=t[:,None]+3.25)
    valid &= windows(unblocked).sum(2)>=7
    # El reposo no interviene en el tiempo ni modifica la estimación de la amplitud de las redes.
    med=np.maximum(abs(np.median(windows(s),axis=2))/div,abs(np.median(windows(c),axis=2))/dev)
    quality=np.maximum(med,np.partition(windows(err),5,axis=2)[:,:,5]*.5)
    loss=np.where(valid&ok[:,None],quality,99.)
    j=loss.argmin(1)
    return loss.min(1),CLOCK[j],central,local

def evidence(z,a,b,raw):
    branches=[estimate(x) for x in raw]
    v=raw[1]
    m=maps(z,v)
    q=optical(z,v,m)
    times=np.stack([x['estimate'] for x in [b,*branches]])
    t=times.mean(0)
    q['estimate']=t
    q['spread']=np.ptp(times,axis=0)
    q['prior']=abs(t-a['estimate'])
    q['support61']=a['event']
    q['confidence']=np.mean([x['score'] for x in [b,*branches]],axis=0)
    q['event']=np.min([x['event'] for x in [b,*branches]],axis=0)
    q['first']=np.min([x['initial'] for x in [b,*branches]],axis=0)
    q['tail']=np.mean([x['upper'] for x in [b,*branches]],axis=0)
    q['coverage'],q['clear'],q['lost']=observability(q,t)
    q['confirm'],q['stable'],q['central'],q['local']=corroboration(z,m,q,t)
    q['bright']=core(v['spec']).mean(-1)
    q['anyLight']=q['bright'].max(1)
    q['tailLight']=np.median(q['bright'][:,-6:],1)
    q['ratio']=abs(q['endpoint'])/np.maximum(.01,q['amp'])
    q['angles']=np.mean(v['r'],axis=0)
    return q

def eligible(q,p):
    t=q['estimate']
    common=(q['coverage']&(q['first']>.23)&(q['event']>=.85)&(q['tail']<=.025)&
            (q['spread']<=p['agreement'])&(q['confidence']>=p['score'])&(t>=.8)&(t<=p['horizon']))
    # Reposo compatible al final o en un tramo limpio sostenido posterior al tiempo predicho.
    # No usar una sola coincidencia breve para levantar un veto del lector de referencia.
    corroborated=(q['confirm']<=p['tolerance'])
    if p['finalCheck']:corroborated|=q['vet']&(t<=3.)&(q['ratio']<=.15)
    return common&corroborated

def apply63(rows,z,prior,q,p):
    out=list(prior)
    mask=eligible(q,p)
    for j,i in enumerate(z['index']):
        r=rows[i]
        if out[i] is not None or not old.allow(r['why']) or not mask[j]:continue
        e=make_event(r,q,j)
        if 0<e['t90']<=e['at']-e['onset']<=10.:out[i]=e
    return out
