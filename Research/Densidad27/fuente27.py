"""¿Es compatible el campo del pulpejo con una sola luz aditiva de color?"""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from optica27 import valid,decompose,INNER,OUTER,chromatic


def signature(v):
    # Una sola fuente aditiva varía ante todo en intensidad entre los parches.
    # La primera dirección se ajusta a cada vídeo sin fijar un color de luz.
    _,d,b=np.linalg.svd(v,full_matrices=False)
    axis=b[0]*(-1. if b[0,1]<0 else 1.)
    length=np.maximum(0.,v@axis)
    residual=v-length[:,None]*axis
    energy=np.linalg.norm(v)+.002
    if len(v)!=25:
        return np.r_[axis,d/energy,np.linalg.norm(residual)/energy]
    return np.r_[axis,d/energy,np.linalg.norm(residual)/energy,
                 np.linalg.norm(residual[INNER])/energy,np.linalg.norm(residual[OUTER])/energy,
                 (np.mean(length[INNER])-np.mean(length[OUTER]))/energy]


def field(v):
    r,g,b=v.T
    z=np.column_stack([v,g-r,b-r,g-b])
    inner,outer=z[INNER].mean(0),z[OUTER].mean(0)
    return np.r_[np.median(z,0),z.std(0),inner,outer,inner-outer,
                 inner/(.004+np.linalg.norm(inner[:3])),outer/(.004+np.linalg.norm(outer[:3])),
                 (g>r).mean(),(r<.4*g).mean(),signature(v)]


def features(s):
    t=s['t']
    # Medianas en la zona ya descubierta. Nunca leer el nombre, la cámara,
    # las etiquetas del vídeo ni la posición de la escena simulada.
    def window(l,h):
        mask=(t>=l)&(t<h)
        return np.median(s['y'][mask],0) if mask.any() else s['y'][np.argmin(abs(t-.5*(l+h)))]
    v=np.stack([window(.35,.78),window(.84,1.40),window(1.65,2.85),window(3.2,5.4)])
    # La gamma nominal sólo aproxima la intensidad. Incluir ambas representaciones.
    linear=np.exp(2.2*s['base'])*np.expm1(2.2*v)
    z=chromatic(v,s['base'])
    stack=[]
    for a in (v,linear):
        stack.extend([field(a[0]),field(a[1]),field(a[0]-a[2]),field(a[1]-a[3])])
        stack.extend([signature(a.reshape(-1,3)),signature(a[:,INNER].reshape(-1,3))])
    stack.extend([z[:,INNER].mean(1),z[:,OUTER].mean(1),z.std(1)])
    x=np.concatenate(stack)
    if not np.isfinite(x).all():
        raise ValueError('Datos ópticos no finitos')
    return x


def extract(path):
    with np.load(path) as f:
        o=dict(f)
    return (path.stem,str(o['digest']),features(decompose(o))) if valid(o) else None


def run(z,split):
    files=sorted((z/split/'cache').glob('*.npz'))
    if not files:
        raise ValueError('Faltan archivos de entrada')
    with ProcessPoolExecutor(5) as pool:
        samples=[v for v in pool.map(extract,files,chunksize=8) if v is not None]
    keys,hashes,x=zip(*samples)
    with (z/(split+'-fuente.npz')).open('xb') as f:
        np.savez(f,keys=keys,hashes=hashes,x=np.stack(x))
    print(split,len(keys),x[0].shape,flush=True)


if __name__=='__main__':
    for s in sys.argv[2:]:
        run(Path(sys.argv[1]),s)
