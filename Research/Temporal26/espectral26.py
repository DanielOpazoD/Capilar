"""Contrastes cromáticos por zona que eliminan un brillo neutro o de pendiente lineal."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import interp1d
from campo26 import valid


def opponent(delta):
    # Anula todo reflejo aditivo [a+b, a, a-b], en las unidades lineales de la hipótesis.
    return delta[...,1]-.5*(delta[...,0]+delta[...,2])


def linear(data,model):
    if model==0:
        return np.where(data<=.04045,data/12.92,((data+.055)/1.055)**2.4)
    if model==1:
        return data**1.85/[1.13,.91,.79]
    raw = data**2.55
    return raw/np.maximum(.45,1.27-.72*raw)


def local(x,ring,mask):
    # Mismo número de columnas en la punta y en la falange. Referencia próxima.
    witness = np.median(ring.reshape(len(x),4,9),axis=1)[:,2:7]
    contrast = (x.reshape(len(x),5,5)-witness[:,None,:]).reshape(len(x),25)
    safe = np.maximum(mask.sum(axis=1),1.e-5)
    weighted = (mask*contrast).sum(axis=1)/safe
    return np.column_stack([np.mean(x,1),np.mean(ring,1),weighted,contrast.std(axis=1),
                            np.quantile(contrast,[.15,.5,.85],axis=1).T])


def spectral(obs):
    t = obs['t']
    tail = t>=t[-1]-1.4
    rgb = np.concatenate([obs['aligned'],obs['shaft'],obs['background'][:,None]],axis=1).astype(float)/255.
    clipped = (rgb[:,:25].max(axis=2)>.97)|(rgb[:,:25].min(axis=2)<.06)
    parts = [np.mean(clipped,axis=1)]
    for j in range(3):
        signal = linear(rgb,j)
        rest = np.median(signal[tail],axis=0)
        # Compensar ganancias por canal. El fondo se mide aparte del dedo.
        bg = (signal[:,-1]+.003)/(rest[-1]+.003)
        ref = np.median((signal[:,25:-1]+.01)/(rest[25:-1]+.01),axis=1)
        gain = gaussian_filter1d(.68*bg+.32*ref,1.2,axis=0).clip(.40,2.5)
        residual = signal[:,:-1]/gain[:,None,:]-rest[:-1]
        energy = np.maximum(0,residual[:,:25].min(axis=2))
        weight = np.where(clipped,.01,1.)/(1+(energy/.052)**2)
        for v in (opponent(residual),residual[:,:,1]-residual[:,:,0],residual[:,:,0]):
            parts.append(local(v[:,:25],v[:,25:],weight))
        # El primer ensayo sin compensar protege cuando el fondo se mueve.
        direct = opponent(signal[:,:-1]-rest[:-1])
        parts.extend([local(direct[:,:25],direct[:,25:],weight),gain,weight.mean(axis=1)])
    data = gaussian_filter1d(np.column_stack(parts),.65,axis=0)
    data -= np.median(data[tail],axis=0)
    axis = np.arange(0,12.51,.0625)
    return interp1d(t,data,axis=0,bounds_error=False,fill_value=(data[0],data[-1]))(axis).astype('f')


def encode(path):
    with np.load(path) as f:
        obs = dict(f)
    if not valid(obs):
        raise ValueError('Registro incompleto')
    return str(obs['digest']),spectral(obs)


def cache(root,s):
    out = root/'espectral'
    out.mkdir(exist_ok=True)
    with np.load(root/(s+'.npz')) as f:
        keys,hashes = f['keys'],f['hashes']
    with ProcessPoolExecutor(5) as pool:
        results = list(pool.map(encode,(root/s/'cache'/(k+'.npz') for k in keys),chunksize=5))
    if not np.array_equal(hashes,[h for h,_ in results]):
        raise ValueError('Se mezclaron fuentes')
    x = np.stack([features for _,features in results])
    np.savez(out/(s+'.npz'),keys=keys,hashes=hashes,x=x)
    print(s,x.shape,flush=True)


if __name__=='__main__':
    for part in sys.argv[2:]:
        cache(Path(sys.argv[1]),part)
