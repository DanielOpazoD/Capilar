"""Representación temporal compacta sólo a partir de fotogramas registrados."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d
from campo26 import valid
from optica27 import INNER,OUTER
from banco30 import SETS

# El extremo observado en los exámenes está alrededor de 15 s. No inventar
# una meseta en un archivo corto. El canal de máscara señala la falta de datos.
AXIS=np.arange(2,106,dtype=float)/8.
EARLY=(AXIS>=.375)&(AXIS<=.875)
TRAIN={'estudio':(27,1260),'aprende':(28,1800),'destellos':(28,864),
       'ritmos':(29,2160),'orientar':(29,1320),'forma30':(30,3360)}


def origin(b,s):
    ver=TRAIN[s][0] if s in TRAIN else 30
    return b if ver==30 else b.parent/f'r{ver}'


def length(s):
    if s in TRAIN:
        return TRAIN[s][1]
    _,n,m=SETS[s]
    return n*m


def interp(x,t):
    i=np.clip(np.searchsorted(t,AXIS),1,len(t)-1)
    z=np.clip((AXIS-t[i-1])/(t[i]-t[i-1]),0.,1.)
    y=gaussian_filter1d(x,.68,axis=0,mode='nearest')
    return y[i-1]+z[:,None]*(y[i]-y[i-1])


def usable(o):
    return (valid(o) and all(k in o and np.isfinite(o[k]).all() for k in
            ('aligned','central','shaft','background','tip','xy','quality')) and o['tip'][2]>1)


def features(o,*,reference=None):
    if not usable(o):
        raise ValueError('Seguimiento insuficiente')
    t=np.asarray(o['t'],float)
    last=t>=t[-1]-1.4
    initial=(t>=.36)&(t<=.86)
    if not initial.any():
        initial=np.arange(len(t))<3
    raw=np.concatenate([o['aligned'],o['central'],o['shaft'],o['background'][:,None]],1).astype(float)/255.
    rgb=np.log(np.clip(raw,.04,.98))
    rest=np.median(rgb[last],axis=0) if reference is None else reference
    if rest.shape!=rgb.shape[1:] or not np.isfinite(rest).all():
        raise ValueError('Referencia de color incompatible')
    z=rgb-rest
    shaft=z[:,50:86]
    # Reservar una franja de la falange para contrastar la referencia.
    ref=np.median(shaft[:,:18],axis=1)
    check=np.median(shaft[:,27:],axis=1)
    background=z[:,-1]
    # Color de la zona central, anillo y referencia proximal y lejana.
    parts=[ref,check,background,shaft.std(1),shaft[:,:18].std(1)]
    for start in [0,25]:
        patch=z[:,start:start+25]
        core=patch[:,INNER].mean(1)
        ring=patch[:,OUTER].mean(1)
        cc=patch-ref[:,None]
        g,b=cc[:,:,1]-cc[:,:,0],cc[:,:,2]-cc[:,:,0]
        layout=patch.reshape(len(t),5,5,3)
        parts.extend((core,ring,core-ref,core-background,core-ring,patch.std(1),
                      layout[:,0].mean(1)-layout[:,-1].mean(1),
                      layout[:,:,0].mean(1)-layout[:,:,-1].mean(1)))
        for v in (g,b):
            # Medir si la variación tardía conserva la huella espacial inicial.
            a=v[initial].mean(0)
            a=a-a.mean()
            slope=v@a/(a@a+.015)
            parts.extend((v.mean(1),v.std(1),np.median(v,axis=1),slope,
                          v[:,INNER].mean(1)-v[:,OUTER].mean(1)))
    # Canales redundantes con iluminación de referencia diferente. Normalizar
    # amplitudes dentro de cada video, con denominador acotado ante controles.
    delta=z[:,INNER].mean(1)
    for gain in (np.zeros_like(ref),ref,check,background):
        r,g,b=(delta-gain).T
        q=np.column_stack([g-r,b-r,g-.5*r-.5*b])
        scale=np.maximum(.030,abs(q[initial].mean(0)))
        parts.extend((q,q/scale))
    pose=(o['xy']-np.mean(o['xy'][last],axis=0))/float(o['tip'][2])
    support=((raw[:,:25]>.055)&(raw[:,:25]<.96)).mean(1)
    parts.extend((pose,support,o['quality'],(raw[:,50:86]<.065).mean((1,2))))
    seq=interp(np.column_stack(parts),t)
    # Contexto constante útil para interpretar la respuesta de la cámara.
    level=np.r_[rest[INNER].mean(0),rest[50:68].mean(0),rest[INNER].std(0)]
    seq=np.column_stack([seq,np.broadcast_to(level,(len(AXIS),len(level))),
                         (AXIS>=t[0])&(AXIS<=t[-1])])
    if not np.isfinite(seq).all():
        raise ValueError('Serie no finita')
    return seq.astype('f')


def one(path):
    with np.load(path) as f:
        o=dict(f)
    if not usable(o):
        return None
    return path.stem,str(o['digest']),features(o)


def file(b,s):
    return b/'series'/(s+'.npz')


def extract(b,s):
    files=sorted((origin(b,s)/s/'cache').glob('*.npz'))
    if len(files)!=length(s):
        raise ValueError('Observaciones incompletas en '+s)
    with ProcessPoolExecutor(5) as pool:
        records=[v for v in pool.map(one,files,chunksize=10) if v is not None]
    keys,hashes,x=zip(*records)
    dest=file(b,s)
    dest.parent.mkdir(exist_ok=True)
    with dest.open('xb') as stream:
        np.savez(stream,keys=keys,hashes=hashes,x=np.stack(x))
    print(s,len(files),len(keys),x[0].shape,flush=True)


if __name__=='__main__':
    for s in sys.argv[2:]:
        extract(Path(sys.argv[1]),s)
