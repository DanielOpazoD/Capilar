"""Comprobar que el pulpejo estuvo visible antes de presionar, solo como veto de rescate."""
import numpy as np
from extraer33 import decode,BUILD
from red32 import predict,load,GRID
from escena32 import reduced


def rest(path,o):
    # Nunca se usa este color para definir el nivel del 90 %.
    t,im,_=decode(path)
    onset=float(o['onset'])
    if onset-t[0]<1.10:
        return False
    ids=np.argmin(abs(t[None,:]-t[0]-np.array([.07,.22,.37])[:,None]),1)
    if len(set(ids))!=3 or t[ids[-1]]>=onset-.60:
        return False
    prev=reduced(im[np.argmin(abs(t-onset+.38)),:,:,::-1])
    inp=np.stack([np.concatenate((prev,reduced(im[i,:,:,::-1])),2) for i in ids])
    c,m,labels=predict(load(BUILD/'r32'/'partes32.pt'),inp)
    near=((GRID[None]-c[:,None,None,:])**2).sum(-1)<=6.**2
    tissue=(near&(labels[:,1]==1)).sum((1,2))/near.sum((1,2))
    centers=o['xy']+np.asarray(o['pose'][3:5])*o['tip'][2]
    idx=np.argmin(abs(o['t']-.55))
    if (m<.65).any() or (tissue<.70).any() or np.max(np.linalg.norm(c-centers[idx],axis=1))>8.:
        return False
    # Medianas de discos pequeños en coordenadas de imagen, no el fondo ni la uña.
    y,x=np.indices((160,90))
    def color(i,p):
        rgb=im[i][(x-p[0])**2+(y-p[1])**2<=5.**2]
        if len(rgb)<45:
            return np.nan
        b,g,r=np.median(rgb,axis=0)
        return np.log((g+1.)/(r+1.))
    before=[color(i,p) for i,p in zip(ids,c,strict=True)]
    late=[]
    for k in (-1,-4,-7):
        j=np.argmin(abs(t-onset-o['t'][k]))
        late.append(color(j,centers[k]))
    return bool(np.ptp(before)<.040 and abs(np.median(before)-np.median(late))<.055)
