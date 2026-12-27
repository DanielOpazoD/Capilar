"""Del video al campo registrado. Las etiquetas geométricas nunca llegan a esta capa."""
import cv2 as cv
import numpy as np
from pixeles61 import extract,CLOCK,prev,anchor,templates,edges,offset

def sample(t,im):
    legacy,reason=extract(t,im)
    if legacy is None:return None,reason
    meta=anchor(t,im)
    j=meta['index']
    parts=templates(edges(im[j]),meta)
    theta=np.deg2rad(meta['pose'][2])
    c,s=np.cos(theta),np.sin(theta)
    transform=np.array([[c,s],[-s,c]])*meta['radius']/9.
    grid=np.stack(np.meshgrid(np.arange(24)-11.5,np.arange(32)-9.5),-1)
    coords=(grid@transform+legacy['center']).astype('f')
    times=CLOCK+legacy['onset']
    ids=np.searchsorted(t,times).clip(1,len(t)-1)
    ids-=abs(t[ids-1]-times)<=abs(t[ids]-times)
    def one(k):
        delta,conf,_=offset(edges(im[k]),parts)
        local=coords+np.asarray(delta,'f')
        visible=(local[:,:,0]>=0)&(local[:,:,0]<=89)&(local[:,:,1]>=0)&(local[:,:,1]<=159)
        pic=cv.remap(im[k],local,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        return pic,delta,float(visible[:20].mean()),conf
    pic,shift,visible,conf=zip(*(one(k) for k in ids))
    rest,_,_,quality=one(0)
    # Las 48 coordenadas coinciden con los centros de bloques de 4 por 4 en la vista de 32 por 24.
    fields=coords.reshape(8,4,6,4,2).mean((1,3))
    return dict(legacy,z=np.stack(pic),zr=rest,geom=dict(shift=np.stack(shift),grid=fields,axes=transform,
            times=t[ids],reference=t[j],radius=meta['radius']),visible=float(min(visible)),qr=quality),reason

def read(path):
    return sample(*prev.decode(path)[:2])
