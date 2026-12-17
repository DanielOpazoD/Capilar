"""Comprobaciones observables. Una zona que pierde el color cerca del cruce no vota."""
import numpy as np
import cv2
from reposo62 import vet,delta
from inferir62 import guard
from decision62 import estimate
from pixeles61 import CLOCK

def maps(z,p):
    # Doce zonas de pulpejo y ocho de referencia, centro del bloque desplazado por la red.
    grid=np.stack(np.meshgrid(np.arange(6)*4+1.5,np.arange(8)*4+1.5),-1).astype('f')
    coords=grid+p['flow']
    inside=(abs(coords-[11.5,15.5])<=[10.5,14.5]).all(-1)
    def grab(img,c):
        # Promedio local de 3x3 alrededor de la posición subpíxel.
        return cv2.remap(cv2.blur(img,(3,3)),c,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    field=np.stack([grab(row.reshape(-1,24,3),(c+np.arange(64,dtype='f')[:,None,None,None]*
                           np.array([0.,32.],'f')).reshape(64*8,6,2)).reshape(64,8,6,3)
                    for row,c in zip(z['z'],coords)])
    rest=np.stack([grab(pic,grid) for pic in z['zr']])
    def opponent(c):
        return 100.*np.log((c[...,1]+8.)/(c[...,2]+8.))
    ref=opponent(rest)
    contrast=opponent(field)-ref[:,None]
    # El indicador de recorte se calcula además sobre los píxeles originales, sin suavizado.
    clip=(z['z'].max(-1)>=250).reshape(len(field),64,8,4,6,4).mean((3,5))
    invisible=~inside|(field.max(-1)>=248)|(clip>=.25)
    good=(~invisible)&(p['valid']>=.61)&(p['sigma']<.85)&(p['spec']<.095)
    return dict(ok=good,drop=contrast,sat=invisible,clip=clip,coords=coords,field=field)

def core(x):
    return x[:,:,1:4,1:5].reshape(len(x),64,12)

def optical(z,p,m):
    g=guard(z)
    # Comprobar el retorno en zonas de tejido, sin reescalar el nivel del 90 % con el reposo.
    delta_color=core(m['drop'])
    q=core(m['ok'])
    palm=core(m['sat'])
    free=q.sum(-1)
    c=np.median(delta_color,axis=-1)
    prox=np.median(m['drop'][:,:,5:7,1:5],axis=(-2,-1))
    # Una referencia cromática distante que diverge invalida la comprobación por zonas.
    s=c-prox
    start=np.median(s[:,1:7],1)
    end=np.median(s[:,-6:],1)
    amp=start-end
    u=s.reshape(len(s),8,8).mean(-1)
    compatible=(np.abs(end)<.075*np.maximum(.01,amp))
    local=((free[:,-6:]>=6).sum(1)>=4)&((free[:,1:7]>=6).sum(1)>=4)
    zone=(g['ok']&local&(amp>=1.5)&compatible&((np.diff(u,axis=1)<0).sum(1)>=4)&
          (z['qr']>=.28)&(np.abs(np.median(prox[:,-6:],1))<1.8))
    return dict(general=g['ok'],vet=vet(z)['ok'],zone=zone,amp=amp,
         difference=delta(z),endpoint=end,free=free,saturated=palm.sum(-1),signal=s)

def observability(local,t):
    # ±0,45 s alrededor del tiempo estimado. No se usa el tiempo objetivo.
    target=np.abs(CLOCK[None]-t[:,None])<=.45
    count=target.sum(1)
    available=((local['free']>=5)&target).sum(1)
    blackout=((local['saturated']>=7)&target).any(1)
    good=(count>=4)&(available>=.67*count)&~blackout
    return good,available/np.maximum(1,count),blackout

def readout(z,p):
    q=estimate(p)
    m=maps(z,p)
    v=optical(z,p,m)
    q['coverage'],q['clear'],q['lost']=observability(v,q['estimate'])
    q.update(v)
    return q
