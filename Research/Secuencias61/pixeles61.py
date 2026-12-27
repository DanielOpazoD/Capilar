"""Del video a dos campos de píxeles. No recibe etiquetas, máscaras ni tiempos del simulador."""
import cv2 as cv
import numpy as np
from plantilla44 import edges,templates,offset
from registro44 import anchor
from candidato60 import prev

CLOCK=np.linspace(.35,9.80,64)
H,W=24,12

def extract(t,im):
    meta=anchor(t,im)
    if meta is None:return None,'sin blanco'
    t0=meta['onset']
    if t0<.3 or t[-1]<t0+CLOCK[-1]-.061 or meta['at']>t0+10.:return None,'ventana incompleta'
    parts=templates(edges(im[meta['index']]),meta)
    if len(parts)<2:return None,'sin referencia'
    roll=np.deg2rad(meta['pose'][2])
    ca,sa=np.cos(roll),np.sin(roll)
    center=prev.grid(meta,np.zeros(2))[12]
    r=meta['radius']
    x,y=np.meshgrid(np.linspace(-.84,.84,W),np.linspace(-.85,1.12,16))
    a,b=np.meshgrid(np.linspace(-.73,.73,W),np.linspace(1.36,2.65,8))
    dx=np.vstack([center[0]+r*(x*ca-y*sa),meta['origin'][0]+r*(a*ca-b*sa)]).astype('f')
    dy=np.vstack([center[1]+r*(x*sa+y*ca),meta['origin'][1]+r*(a*sa+b*ca)]).astype('f')
    indices=np.searchsorted(t,t0+CLOCK)
    indices=indices.clip(1,len(t)-1)
    indices-=abs(t[indices-1]-t0-CLOCK)<abs(t[indices]-t0-CLOCK)
    if (abs(t[indices]-t0-CLOCK)>.062).any() or len(set(indices))!=len(CLOCK):
        return None,'tiempos irregulares'
    def chip(k):
        shift,q,_=offset(edges(im[k]),parts)
        u,v=dx+float(shift[0]),dy+float(shift[1])
        if u.min()<0 or v.min()<0 or u.max()>89 or v.max()>159:q=0.
        return cv.remap(im[k],u,v,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE),q
    frames,q=zip(*(chip(k) for k in indices))
    # El color de reposo se guarda solo como comprobación local. No entra en la red.
    rest,support=chip(0)
    return dict(x=np.stack(frames),q=np.asarray(q,'f'),rest=rest,support=support,
                onset=t0,at=max(meta['at'],float(t[indices[-1]])),center=center.tolist()),'ok'

def observe(path):
    t,im,_=prev.decode(path)
    return extract(t,im)
