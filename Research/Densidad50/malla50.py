"""Sondeo nativo de posiciones anidadas con soporte temporal compartido."""
from hashlib import sha256
from pathlib import Path
import cv2 as cv
import numpy as np
from trazas49 import frame
from huella47 import grid

cv.setNumThreads(1)
SIDES = (3,5,9,17,33)
F = np.float32
EPS = 1.e-6
FINE = .6+.1*np.arange(91)

def native(path,end,start):
    cap = cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    time,frames = [],[]
    try:
        while True:
            ok,a = cap.read()
            if not ok:
                break
            t = cap.get(cv.CAP_PROP_POS_MSEC)/1000.
            if t>end+EPS:
                break
            if t>=start-EPS:
                if a.shape[1]>a.shape[0]:
                    a = cv.rotate(a,cv.ROTATE_90_CLOCKWISE)
                time.append(t)
                frames.append(a)
    finally:
        cap.release()
    return np.asarray(time),frames

def lattice(m):
    _,_,roll,dx,dy = m['pose']
    a = np.deg2rad(roll)
    rotation = np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
    def mesh(left,right,bottom,top,n,k):
        u,v = np.meshgrid(np.linspace(left,right,n),np.linspace(bottom,top,k))
        return np.c_[u.ravel(),v.ravel()]@rotation
    core = mesh(-.51,.51,-.48,.48,33,33)+[dx,dy]
    ref = mesh(-.76,.76,1.36,2.62,17,9)
    pos = np.asarray(m['origin'])+m['radius']*np.vstack([core,ref])
    assert np.allclose(pos[:1089].reshape(33,33,2)[::8,::8].reshape(25,2),grid(m,[0.,0.])[:25])
    return pos

def projected(path,z,b):
    m = z['m']
    onset = m['onset']
    t,images = native(path,b['at'],onset+.54)
    ids = (z['at']<=b['at']+1.e-7)&(z['support']>=.4)&(z['spread']<1.25)
    stamps = z['at'][ids]
    if not images or len(stamps)<2:
        return
    near = np.abs(t[:,None]-stamps).min(1)
    valid = near<=.21
    tt = t[valid]
    if len(tt)<100 or tt[0]>onset+.8 or tt[-1]<onset+9.45 or np.diff(tt).max()>.55:
        return
    h,w = images[0].shape[:2]
    shift = np.stack([np.interp(tt,stamps,col) for col in z['delta'][ids].T],1)
    coords = ((lattice(m)[None]+shift[:,None]+.5)*[w/90.,h/160.]-.5).astype('f')
    ok = ((coords>=0)&(coords<=[w-1,h-1])).all(2)
    if ok[:,:1089].mean()<.98 or ok[:,1089:].mean()<.9:
        return
    blocks = []
    which = np.flatnonzero(valid)
    for start in range(0,len(tt),48):
        r = slice(start,start+48)
        chunk = np.vstack([images[j] for j in which[r]])
        x = coords[r,:,0].clip(0,w-1)
        y = coords[r,:,1].clip(0,h-1)+h*np.arange(len(x),dtype=F)[:,None]
        blocks.append(cv.remap(chunk.astype('f'),x,y,cv.INTER_LINEAR))
    rgb = np.vstack(blocks)[:,:,::-1]/F(255.)
    return tt-onset,rgb,coords,ok,w

def build(path,z):
    b = frame(z) if z else None
    if not b:
        return
    p = projected(path,z,b)
    if not p:
        return
    time,rgb,coords,ok,width = p
    # Todas las mallas usan la misma falange, el mismo instante límite y el mismo
    # origen de contraste. El reposo queda fuera del estimador de tiempo.
    logs = np.log(rgb.clip(.025,.98))*F(100.)
    ref = logs[:,1089:].reshape(len(time),9,17,3)
    near = np.median(ref[:,:4].reshape(len(time),-1,3),axis=1)
    far = np.median(ref[:,5:].reshape(len(time),-1,3),axis=1)
    base = .5*(near+far)
    tail = time>=8.75
    yy = logs[:,:1089]-base[:,None]
    yy -= np.median(yy[tail],axis=0,keepdims=True)
    light = yy[:,:,0]
    color = .45*yy[:,:,1]+yy[:,:,2]-1.45*light
    g = yy[:,:,1]-light
    valid = (np.max(rgb[:,:1089],axis=2)<.97)&(np.min(rgb[:,:1089],axis=2)>.025)&ok[:,:1089]
    middle = np.median(light,axis=1,keepdims=True)
    excess = np.maximum(0.,light-middle)
    weight = valid/(1.+(excess/2.4)**2+np.maximum(light-1.,0.)**2/20.)
    y,x = np.mgrid[-1:1:33j,-1:1:33j]
    spatial = np.stack([x.ravel(),y.ravel(),(x*x+y*y).ravel()-.7]).astype('f')
    results = []
    unique = []
    # Solo para la auditoría geométrica. No es una medida de independencia estadística.
    pix = np.rint(coords[:,:1089]).astype('i')
    flat = pix[:,:,0]+width*pix[:,:,1]
    positions = np.arange(1089).reshape(33,33)
    for side in SIDES:
        stride = 32//(side-1)
        ix = positions[::stride,::stride].ravel()
        distinct = np.sort(flat[:,ix],axis=1)
        unique.append(float(1.+(np.diff(distinct,axis=1)!=0).sum(1).mean()))
        c,l,w = color[:,ix],light[:,ix],weight[:,ix]
        med = np.median(c,1)
        denom = np.maximum(w.sum(1),.1)
        clean = (c*w).sum(1)/denom
        clean = np.where(w.mean(1)>.06,clean,med)
        grad = ((c-clean[:,None])*w)@spatial[:,ix].T/denom[:,None]
        series = np.c_[med,clean,np.median(l,1),np.std(l,1),np.std(c,1),
                   np.median(g[:,ix],1),w.mean(1),grad,near-far]
        results.append(series)
    a = np.asarray(results,dtype='f')
    assert a.shape==(5,len(time),13) and np.isfinite(a).all()
    return dict(time=time,values=a,pixels=unique,at=b['at'],onset=b['onset'],width=width,
                count=len(time),has=bool(b['rest'].any()))
