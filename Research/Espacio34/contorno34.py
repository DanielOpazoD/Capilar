"""Comprobación espacial de los huecos del seguimiento cuando el color de la punta cambia."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import os
import sys

import cv2 as cv
import numpy as np

from extraer33 import BUILD,decode,sampled,paired,read_patch
from rejilla34 import ROOT,source,storage
from observar30 import pose,pose_estimate
from extraer import traces
from campo import contact_order
from senal30 import usable
from seguir32 import anchor,localize,identity,load
from testigo32 import witness
from reposo33 import rest

ALLOWED=('seguimiento','hueco temporal')


def supported(im,tip,z,prev):
    # Región inferior separada del centro del pulpejo. Localizar sus bordes de
    # nuevo en el canal verde, sin empezar en el máximo del canal rojo.
    x,y,r=tip
    height,width=im.shape[1:3]
    x0,x1=max(0,x-round(1.3*r)),min(width,x+round(1.3*r)+1)
    y0,y1=max(0,y+round(.96*r)),min(height,y+round(2.80*r)+1)
    margin=max(4,round(.55*r))
    left,top=max(0,x0-margin),max(0,y0-margin)
    right,bottom=min(width,x1+margin),min(height,y1+margin)
    template=im[-1,y0:y1,x0:x1,1].copy()
    active=np.zeros(len(im),bool)
    if min(template.shape)<8 or template.std()<12.:
        return active
    for i in np.flatnonzero((z['q']>.76)&(~prev)&(z['t']>=.31)):
        g=cv.matchTemplate(im[i,top:bottom,left:right,1],template,cv.TM_CCOEFF_NORMED)
        _,s,_,(u,v)=cv.minMaxLoc(g)
        err=np.hypot(z['u'][i]-(x+left+u-x0),z['v'][i]-(y+top+v-y0))
        active[i]=(s>=.96 and err<=1.60)
    return active


def recover(path,why,mode="amplio"):
    if why not in ALLOWED:
        return None,'otro motivo'
    t,small,precise=decode(path)
    frames=sampled(t,small)
    axis,im,j,fps=frames
    model=BUILD/'r32'
    site=localize(frames,load(model/'partes32.pt'))
    if site is None:
        return None,'sin sitio'
    tip=anchor(im[-1],site)
    if tip is None:
        return None,'sin punta'
    z=traces(axis,im,j,fps,contact=contact_order,anchor=tip)
    if z is None or z['onset']!=site['onset']:
        return None,'retirada'
    clip=im[-len(z['q']):]
    prev=z['q']>.95
    if mode=='amplio':
        from flujo34 import widen
        widen(clip,tip,z)
    extra=supported(clip,tip,z,prev)
    if mode!='contorno':
        from flujo34 import corroborate
        extra|=corroborate(clip,tip,z,prev)
    keep=(z['t']>=.16)&(prev|extra)
    if keep.sum()<24 or not extra.any():
        return None,'sin apoyo'
    xy=np.column_stack([z['u'][keep],z['v'][keep]])
    o=dict(pose=pose_estimate(pose(BUILD/'r24'),im[-1],tip),tip=np.array(tip),
           t=z['t'][keep],onset=z['onset'],xy=xy,quality=z['q'][keep],fps=fps)
    colors=read_patch(clip[keep],xy,o)
    o.update(aligned=colors[:,:25],central=colors[:,25:50],shaft=colors[:,50:86],background=colors[:,-1])
    if not usable(o):
        return None,'soporte insuficiente'
    if identity(o,site):
        return None,'identidad'
    c,m=witness(im[site['pre']],load(model/'testigo32.pt'))
    center=xy+np.asarray(o['pose'][3:5])*tip[2]
    k=np.searchsorted(o['t']+o['onset'],site['onset']+.50)
    if k>=len(center):
        return None,'intervalo'
    dist=float(np.linalg.norm(c-center[k]))
    if dist>10. or m<.65 or site['after'].min()<.65 or site['mass'].min()<.65:
        return None,'testigo'
    if not rest(path,o):
        return None,'reposo'
    return dict(**paired(t,precise,o),reason='',extra=int(extra.sum()),digest=sha256(path.read_bytes()).hexdigest(),
                distance=dist,mass=m,after=site['after'].min(),confidence=site['mass'].min()),''


def task(job):
    path,why,mode=job
    data,reason=recover(path,why,mode)
    return dict(reason=reason) if data is None else data


def write(job):
    path,why,out,mode=job
    if not out.exists():
        with out.with_suffix('.part').open('wb') as f:
            np.savez(f,**task((path,why,mode)))
        out.with_suffix('.part').replace(out)


def process(bank):
    mode=os.getenv('METODO','amplio')
    folder=ROOT/mode/bank
    folder.mkdir(exist_ok=True,parents=True)
    with np.load(storage(bank)/'series'/(bank+'.npz')) as f:
        jobs=[(source(bank)/'clips'/(k+'.mp4'),str(w),folder/(k+'.npz'),mode)
              for k,w in zip(f['keys'],f['reasons'],strict=True) if w in ALLOWED]
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        list(pool.map(write,jobs,chunksize=4))
    print(bank,'completo',flush=True)


if __name__=='__main__':
    for b in sys.argv[1:]:
        process(b)
