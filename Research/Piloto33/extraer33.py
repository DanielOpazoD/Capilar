"""Extraer tres mediciones de color sobre exactamente la misma trayectoria."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import os
import sys
import time

import cv2 as cv
import numpy as np

from leer import motion
from muestreo24 import patches
from senal30 import usable,features

BUILD=Path(__file__).resolve().parents[2]/'build'
ROOT=BUILD/'r33'
HIST={'forma30':30,'elige30':30,'seleccion31':31,'mezcla31':31,'final31':31,
      'habitual31':31,'camara31':31,'negativos31':31,'pares31':31}
cv.setNumThreads(1)


def decode(path):
    # La entrada a OpenCV ya está decodificada a 8 bits. Evitar una segunda
    # cuantización de los promedios, sin pretender recuperar bits originales.
    cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    if not cap.isOpened():
        raise ValueError('No se pudo abrir el video')
    t,small,precise=[],[],[]
    try:
        while True:
            ok,im=cap.read()
            if not ok:
                break
            sec=cap.get(cv.CAP_PROP_POS_MSEC)/1000
            if sec>40:
                break
            if im.shape[1]>im.shape[0]:
                im=cv.rotate(im,cv.ROTATE_90_CLOCKWISE)
            t.append(sec)
            small.append(cv.resize(im,(90,160),interpolation=cv.INTER_AREA))
            precise.append(cv.resize(im.astype('f'),(90,160),interpolation=cv.INTER_AREA))
    finally:
        cap.release()
    t=np.array(t)
    if len(t)<12 or not np.isfinite(t).all() or not (np.diff(t)>0).all():
        raise ValueError('Faltan marcas de tiempo válidas')
    return t,np.stack(small),np.stack(precise)


def sampled(t,im):
    seed=motion(t,im)
    step=np.median(np.diff(t))
    i=np.arange(len(t))
    a=t[seed]
    mask=((t<a-.8)&(i%5==0))|((t>=a-.8)&(t<=a+.96))|((t>a+.96)&(i%max(1,round(1/(12*step)))==0))
    return t[mask],im[mask],int(mask[:seed].sum()),1./step


def read_patch(frames,xy,o):
    r=float(o['tip'][2])
    _,_,roll,dx,dy=o['pose']
    u,v=xy.T
    a,b=np.meshgrid(np.linspace(-.51,.51,5),np.linspace(-.48,.48,5))
    regions=[patches(frames,u+ox*r,v+oy*r,r,angle,a.ravel(),b.ravel())
             for ox,oy,angle in [(dx,dy,roll),(0.,.13,0)]]
    a,b=np.meshgrid(np.linspace(-.76,.76,9),[1.36,1.79,2.2,2.62])
    regions.append(patches(frames,u,v,r,roll,a.ravel(),b.ravel()))
    regions.append(frames[:,:10].mean((1,2))[:,None,::-1])
    return np.concatenate(regions,axis=1)


def raw(o):
    return np.concatenate([o['aligned'],o['central'],o['shaft'],o['background'][:,None]],1)


def paired(t,precise,o,*,with_legacy=True):
    # Interpolar posición solo a distancias cortas. No aceptar tiempos nuevos
    # durante huecos ni suavizar la retirada o adelantar la primera observación.
    ts=o['t']+o['onset']
    j=np.searchsorted(ts,t).clip(1,len(ts)-1)
    match=j-(abs(t-ts[j-1])<=abs(t-ts[j]))
    direct=abs(t-ts[match])<1.e-5
    if not np.array_equal(match[direct],np.arange(len(ts))):
        raise ValueError('No coincide el reloj de la trayectoria')
    close=(abs(t-ts[match])<=.061)&(t>=ts[0])&(t<=ts[-1])&(ts[j]-ts[j-1]<=.125)
    keep=direct|(close&(t-o['onset']>.96))
    xy=np.column_stack([np.interp(t[keep],ts,x) for x in o['xy'].T]).astype('f')
    rgb=read_patch(precise[keep],xy,o)
    ids=match[keep]
    fp=rgb[direct[keep]]
    # Separar el recálculo en coma flotante de la incorporación de muestras.
    avg=np.add.reduceat(rgb,np.r_[0,np.flatnonzero(np.diff(ids))+1],axis=0)
    avg/=np.bincount(ids).astype('f')[:,None,None]
    return dict(u=raw(o),f=fp,a=avg,n_raw=int(keep.sum()),t=o['t'],x=features(o) if with_legacy else None,
                onset=o['onset'],quality=o['quality'],xy=o['xy'],tip=o['tip'],pose=o['pose'])


def anatomy(frames,base,*,eligible=usable):
    # La aplicación del testigo se puede comprobar aunque el detector original
    # no emita cifra. No se le facilita duración, identidad ni etiquetas.
    from seguir32 import pose,localize,load,observe_samples,anchor,identity
    from testigo32 import witness
    z=localize(frames,load(base/'partes32.pt'))
    if z is None:
        return None,'sin retirada',{}
    tip=anchor(frames[1][-1],z)
    if tip is None:
        return None,'sin punta',{}
    o=observe_samples(frames,pose(base.parent/'r24'),anchor=tip)
    if not eligible(o):
        return None,'seguimiento',{}
    reasons=identity(o,z)
    c,m=witness(frames[1][z['pre']],load(base/'testigo32.pt'))
    k=np.searchsorted(o['t']+o['onset'],z['onset']+.50)
    if k>=len(o['t']):
        return None,'sin soporte',{}
    center=o['xy']+np.asarray(o['pose'][3:5])*o['tip'][2]
    d=float(np.linalg.norm(c-center[k]))
    if d>12. or m<.55:
        reasons.append('testigo')
    return o,' / '.join(reasons),dict(distance=d,mass=m,after=z['after'].min(),
                                     confidence=z['mass'].min())


def extract(path,cache=None):
    digest=sha256(path.read_bytes()).hexdigest()
    if cache is not None:
        with np.load(cache) as f:
            o=dict(f)
        if 'digest' in o and str(o['digest'])!=digest:
            raise ValueError('MP4 histórico alterado')
        if not usable(o):
            return dict(digest=digest,reason='seguimiento')
        t,_,precise=decode(path)
        reason,extra='',{}
    else:
        t,im,precise=decode(path)
        o,reason,extra=anatomy(sampled(t,im),BUILD/'r32')
        if o is None or reason:
            return dict(digest=digest,reason=reason)
    return dict(digest=digest,reason='',**extra,**paired(t,precise,o))


def worker(job):
    path,cache,dest=job
    if dest.exists():
        return
    data=extract(path,cache)
    temp=dest.with_suffix('.part')
    with temp.open('wb') as f:
        np.savez(f,**data)
    temp.replace(dest)


def source(bank):
    if bank in HIST:
        return BUILD/('r'+str(HIST[bank]))/bank
    if bank in ('curso','desarrollo'):
        return BUILD/'r32'/bank
    return ROOT/bank


def batch(bank,ncpu=8):
    src=source(bank)
    dest=ROOT/'trazas'/bank
    dest.mkdir(exist_ok=True,parents=True)
    jobs=[(f,src/'cache'/(f.stem+'.npz') if bank in HIST else None,dest/(f.stem+'.npz'))
          for f in sorted((src/'clips').glob('*.mp4'))]
    if not jobs:
        raise FileNotFoundError(bank)
    start=time.monotonic()
    with ProcessPoolExecutor(ncpu) as pool:
        for i,_ in enumerate(pool.map(worker,jobs,chunksize=6),1):
            if i%300==0 or i==len(jobs):
                print(bank,i,len(jobs),round(time.monotonic()-start,1),flush=True)


if __name__=='__main__':
    for bank in sys.argv[1:]:
        batch(bank,int(os.getenv('NCPU','8')))
