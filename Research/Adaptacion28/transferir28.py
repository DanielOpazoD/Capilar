"""Evidencia observada de que un reflejo atraviesa el pulpejo y la falange."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import interp1d
from scipy.ndimage import gaussian_filter1d
from optica27 import density,INNER,OUTER,valid

# Observaciones reales sobre el reloj de la retirada. La última fila de la
# falange se reserva íntegra y nunca se usa en el selector.
TIME=np.arange(.4,9.81,.10)
FOLD=np.floor((TIME-.399)/.8).astype(int)%4
BINS=np.array([0,4,9,16,26,40,60,len(TIME)])
RED=np.array([.18,1.,.97])


def average(a):
    return np.add.reduceat(a,BINS[:-1],axis=0)/np.diff(BINS)[:,None]


def off_axis(x):
    # Componente de cambio de color ortogonal a una dirección aproximada
    # del blanqueamiento. Conservar también el color completo como control.
    return x-np.sum(x*RED,-1,keepdims=True)*RED/(RED@RED)


def similarities(a,b):
    """Columnas emparejadas, sin buscar un desfase que haga coincidir los relojes."""
    product=np.sum(a*b,0)
    aa=np.sum(a*a,0)
    bb=np.sum(b*b,0)
    e=.00005
    norm=np.sqrt((aa+e)*(bb+e))
    def cosine(x,y):
        return np.sum(x*y,0)/np.sqrt((np.sum(x*x,0)+e)*(np.sum(y*y,0)+e))
    # Predecir la señal de una zona con la otra. Se aprende una amplitud
    # no negativa en tres conjuntos de bloques y se evalúa en el cuarto.
    held=np.zeros_like(a)
    reverse=np.zeros_like(b)
    for k in range(4):
        test=FOLD==k
        ab=np.maximum(0.,product-np.sum(a[test]*b[test],0))
        held[test]=b[test]*np.minimum(5.,ab/(np.sum(b[~test]**2,0)+e))
        reverse[test]=a[test]*np.minimum(5.,ab/(np.sum(a[~test]**2,0)+e))
    def predictability(x,p,s):
        return 1.-np.sum((x-p)**2,0)/(s+e)
    # Una diferencia constante de amplitud importa menos que un cambio de forma.
    upper=average(a)/np.sqrt(aa+e)
    lower=average(b)/np.sqrt(bb+e)
    ma=np.sum(TIME[:,None]*a*a,0)/(aa+e)
    mb=np.sum(TIME[:,None]*b*b,0)/(bb+e)
    secants=np.column_stack([(a[3:]-a[:-3]),(b[3:]-b[:-3])])
    da,db=np.split(secants,2,axis=1)
    return np.vstack([product/norm,cosine(da,db),cosine(a[:20],b[:20]),cosine(a[20:],b[20:]),
                      predictability(a,held,aa),predictability(b,reverse,bb),
                      np.minimum(aa,bb)/np.maximum(aa+e,bb+e),np.abs(ma-mb),ma-mb,
                      np.sqrt(aa),np.sqrt(bb),ma,mb,np.abs(upper-lower),upper-lower]).ravel()


def features(obs):
    if not valid(obs):
        raise ValueError('Seguimiento insuficiente')
    t=obs['t']
    tail=t>=t[-1]-1.4
    x,ok,base=density(np.concatenate([obs['aligned'],obs['shaft'][:,:27]],1),tail)
    z=interp1d(t,x,axis=0,bounds_error=False,fill_value=(x[0],x[-1]))(TIME)
    z=gaussian_filter1d(z,1.25,axis=0,mode='nearest')
    # Dos fuentes espaciales que se estiman por separado. Las diferencias
    # dentro de cada región cancelan buena parte de una ganancia común.
    raw=z[:,INNER].mean(1)
    near=z[:,25:43].mean(1)
    far=np.median(z[:,43:],axis=1)
    tip=raw-far
    shaft=near-far
    a=raw-z[:,OUTER].mean(1)
    region=z[:,25:43].reshape(len(z),2,9,3)
    # Contraste lateral entre el eje central y ambos márgenes de la falange.
    b=region[:,:,3:6].mean((1,2))-region[:,:,[0,1,7,8]].mean((1,2))
    lin=np.exp(2.2*base)*np.expm1(2.2*(z-far[:,None]))
    upper=lin[:,INNER].mean(1)
    lower=lin[:,25:43].mean(1)
    left=np.column_stack([raw,tip,off_axis(tip),a,off_axis(a),upper,
                          np.linalg.norm(off_axis(tip),axis=1),np.linalg.norm(upper,axis=1)])
    right=np.column_stack([near,shaft,off_axis(shaft),b,off_axis(b),lower,
                           np.linalg.norm(off_axis(shaft),axis=1),np.linalg.norm(lower,axis=1)])
    x1=similarities(left,right)
    geom=[]
    for v,w in [(a,b),(upper,lower),(tip,shaft),(off_axis(tip),off_axis(shaft))]:
        angle=np.sum(v*w,1)/(np.linalg.norm(v,axis=1)*np.linalg.norm(w,axis=1)+1.e-6)
        geom.extend([average(angle[:,None]).ravel(),np.quantile(angle[:40],[.15,.50,.85])])
    # El ajuste usa todo el recorrido. Los residuos por bloque son
    # diagnósticos de consistencia temporal y no una predicción en línea.
    extra=[ok[:,:25].mean((0,1)),ok[:,25:].mean((0,1)),np.std(z[:,25:43],(0,1)),
           np.std(z[:,:25],(0,1)),np.std(obs['xy']/float(obs['tip'][2]),axis=0)]
    out=np.concatenate([x1,*geom,*extra]).astype('f')
    if not np.isfinite(out).all():
        raise ValueError('Contrastes no finitos')
    return out


def one(path):
    with np.load(path) as f:
        o=dict(f)
    if not valid(o):
        return None
    return path.stem,str(o['digest']),features(o)


def extract(h,source,s):
    paths=sorted((source/s/'cache').glob('*.npz'))
    if not paths:
        raise ValueError('Faltan observaciones en '+s)
    with ProcessPoolExecutor(4) as pool:
        data=[r for r in pool.map(one,paths,chunksize=10) if r is not None]
    keys,hashes,x=zip(*data)
    with (h/(s+'-luz.npz')).open('xb') as f:
        np.savez(f,keys=keys,hashes=hashes,x=np.stack(x))
    print(s,len(paths),len(keys),len(x[0]),flush=True)


if __name__=='__main__':
    for s in sys.argv[3:]:
        extract(Path(sys.argv[1]),Path(sys.argv[2]),s)
