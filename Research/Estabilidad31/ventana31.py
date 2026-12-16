"""Conservar el registro corto y sustituir exclusivamente el color final de reposo."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
import time
import cv2 as cv
import numpy as np
from leer import decode,motion
from extraer import track
from muestreo24 import patches
from observar30 import pose,observe_samples
from senal30 import features,usable
from seguimiento31 import NAME,SIZE


def read_short(t,im):
    # El movimiento se localiza sólo con los primeros segundos. La referencia
    # programada del simulador no se utiliza para decidir el corte.
    early=t<t[0]+10.
    j=motion(t[early],im[early])
    fps=1./np.median(np.diff(t[early]))
    stride=max(1,round(fps/12.))
    frames=np.arange(len(t))
    keep=np.where(((t<t[j]-.8)&(frames%5==0)) |
                  ((t>=t[j]-.8)&(t<=t[j]+.96)) |
                  ((t>t[j]+.96)&(frames%stride==0)&(t<t[j]+14.)))[0]
    return (t[keep],im[keep],int(np.searchsorted(keep,j)),fps),stride


def terminal(o,base,t,im,stride):
    # Seguir las nuevas imágenes con la misma plantilla del segundo 14.
    # La imagen terminal del registro largo nunca elige ni mueve la plantilla.
    dt=t-o['onset']
    keep=(dt>=22.60)&(dt<24.)&(np.arange(len(t))%stride==0)
    if keep.sum()<8:
        return None
    frames=im[keep]
    x,y,r=map(float,o['tip'])
    _,score,u,v=track(np.concatenate([frames,base[None]]),int(x),int(y),r)
    valid=score[:-1]>.95
    if valid.sum()<8 or np.ptp(dt[keep][valid])<.85:
        return None
    frames=frames[valid]
    u,v=u[:-1][valid],v[:-1][valid]
    _,_,roll,dx,dy=o['pose']
    a,c=np.meshgrid(np.linspace(-.51,.51,5),np.linspace(-.48,.48,5))
    fields=[]
    for ox,oy,rot in [(dx,dy,roll),(0.,.13,0.)]:
        fields.append(patches(frames,u+ox*r,v+oy*r,r,rot,a.ravel(),c.ravel()))
    a,c=np.meshgrid(np.linspace(-.76,.76,9),[1.36,1.79,2.2,2.62])
    fields.append(patches(frames,u,v,r,roll,a.ravel(),c.ravel()))
    bg=cv.resize(frames[:,:10].reshape(-1,90,3),(1,len(frames)),interpolation=cv.INTER_AREA)
    fields.append(bg[:,:,::-1])
    rgb=np.concatenate(fields,axis=1).astype(float)/255.
    return np.median(np.log(rgb.clip(.04,.98)),axis=0)


def observe_windows(path,model):
    t,im=decode(path)
    short,stride=read_short(t,im)
    o=observe_samples(short,model)
    if not usable(o):
        return None
    x=features(o)
    anchor=terminal(o,short[1][-1],t,im,stride)
    return (x,features(o,reference=anchor) if anchor is not None else x,
            anchor is not None,float(o['t'][-1]),float(o['onset']),float(t[-1]-o['onset']))


def init(folder):
    global MODEL
    MODEL=pose(folder)


def one(item):
    path,digest=item
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError('Copia alterada')
    return path.stem,observe_windows(path,MODEL)


def collect(d,name=NAME,count=SIZE*10,dest="ventana31.npz"):
    src=d/name
    done=set()
    data={}
    deadline=time.monotonic()+1100
    with ProcessPoolExecutor(5,initializer=init,initargs=(d.parent/'r24',)) as pool:
        while len(done)<count:
            if time.monotonic()>deadline:
                raise TimeoutError('Banco incompleto')
            truth=src/'truth.jsonl'
            files=[json.loads(r) for r in truth.read_bytes().split(b'\n')[:-1]] if truth.exists() else []
            todo=[(src/'clips'/(r['key']+'.mp4'),r['hash']) for r in files if r['key'] not in done]
            if not todo:
                time.sleep(2)
                continue
            for k,v in pool.map(one,todo,chunksize=5):
                if k in done:
                    raise ValueError('Duplicado')
                done.add(k)
                if v is not None:
                    data[k]=v
            print(len(done),len(data),flush=True)
    keys=sorted(data)
    digest={r['key']:r['hash'] for r in files}
    x,z,ok,last,onset,end=zip(*(data[k] for k in keys),strict=True)
    with (d/dest).open('xb') as f:
        np.savez(f,keys=keys,hashes=[digest[k] for k in keys],short=np.stack(x),
                 long=np.stack(z),available=ok,last=last,onset=onset,end=end)


if __name__=='__main__':
    collect(Path(sys.argv[1]))
