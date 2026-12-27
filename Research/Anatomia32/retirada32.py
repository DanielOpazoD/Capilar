"""Segundo observador de la retirada. No altera los tiempos del examen congelado."""
from pathlib import Path
import sys
import json

import cv2 as cv
import numpy as np

from seguir32 import BUILD,load, predict, reduced, sample, onset


def relative_motion(frames,net):
    t,im,seed,fps = frames
    j = onset(t,im,seed)
    rel = t-t[j]
    out = dict(original=float(t[j]),start=None,bracket=None)
    if rel[0]>-.25 or rel[-1]<.60:
        return out
    i = np.argmin(abs(rel+.38))
    x = np.concatenate([reduced(im[k,:,:,::-1]) for k in [i,-1]],axis=2)
    c,prob,masks = predict(net,x[None])
    pre,post = [cv.resize(a,(90,128),interpolation=cv.INTER_NEAREST_EXACT) for a in masks[0]]
    yy,xx = np.indices(pre.shape)
    u,v = c[0]
    op = (pre>=4)&((xx-u)**2+(yy-v)**2<23.**2)
    ref = (post==2)&(pre<4)&(yy>v+22)
    if prob[0]<.50 or op.sum()<100 or ref.sum()<100:
        return out
    ix = np.flatnonzero((rel>=-.32)&(rel<=.81))
    if len(ix)<5:
        return out
    gray = [cv.cvtColor(im[k,:128],cv.COLOR_BGR2GRAY) for k in ix]
    def flow(a,b):
        f = cv.calcOpticalFlowFarneback(a,b,None,.5,2,11,3,5,1.1,0)
        return np.median(f[op],axis=0)-np.median(f[ref],axis=0)
    steps = np.stack([flow(a,b) for a,b in zip(gray,gray[1:])])
    sec = t[ix]
    dt = np.diff(sec)
    if np.max(dt)>.105:
        return out
    speed = np.linalg.norm(steps,axis=1)/dt
    # Retroceder desde la primera ráfaga fuerte, solo en la dirección de salida.
    bursts = np.flatnonzero((speed>=22.)&(np.convolve(speed,[1.,1.,1.],mode='same')>=43.))
    if not len(bursts):
        return out
    k = int(bursts[0])
    axis = steps[k:k+3].sum(0)
    if np.linalg.norm(axis)<1.6:
        return out
    v = steps@(axis/np.linalg.norm(axis))/dt
    if v[k]<6.:
        return out
    while k>0 and v[k-1]>=4.5:
        k-=1
    if k==0:
        return out
    return dict(out,start=float(sec[k]),bracket=sec[k:k+2].tolist(),peak=float(speed.max()),
                samples=np.column_stack([sec[1:],v]).round(4).tolist())


if __name__=='__main__':
    rec = relative_motion(sample(Path(sys.argv[1])),load(BUILD/'r32/partes32.pt'))
    with Path(sys.argv[2]).open('x') as f:
        print(json.dumps(rec,allow_nan=False),file=f)
