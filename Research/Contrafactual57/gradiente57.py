"""Densidad espacial en el pulpejo. Las coordenadas se normalizan a la malla de contacto."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from malla57 import ALL,COARSE,UNIFORM,FOLDER
from espectro57 import centered,smooth
from reconstruir57 import reconstruct

IDS = np.argmin(((ALL[None]-UNIFORM[:,None])**2).sum(2),1)
assert len(set(IDS))==49 and np.allclose(ALL[IDS],UNIFORM)
GRIDS = ('media','base25','fija49','adaptativa49','densa81')
def interpolate():
    # Solo se interpola la corrección de baja frecuencia. El color fino se vuelve a medir.
    d = abs(ALL[:,None]-ALL[COARSE][None])
    w = np.maximum(0.,1.-4.*d).prod(2)
    assert np.allclose(w.sum(1),1.) and np.array_equal(w[COARSE],np.eye(25))
    return w.T.astype('f')

W = interpolate()

def signals(u,a,b):
    power = reconstruct(a,b)
    v = centered(np.log((a.astype('f')/65535.).clip(.025,.98)))
    ref = .5*(np.median(v[:,:,50:68],2)+np.median(v[:,:,68:86],2))
    rgb = smooth(np.log((u.astype('f')/65535.).clip(.025,.98))-ref[:,:,None])
    r,g,h = (100.*centered(rgb)).transpose(3,0,1,2)
    raw = centered(h+.45*g-1.45*r)
    brightness = (r+g+h)/3.
    tissue = raw+(power['clean']-power['raw'])@W
    return np.stack((raw,brightness,tissue),axis=1)

def select(x):
    # Usar únicamente la malla base. Para cada arista se estima la energía del gradiente
    # y la parte de ese cambio que no acompaña al brillo.
    proto = x[:,:,COARSE].reshape(3,46,5,5)
    boundary = np.arange(25).reshape(5,5)
    def energy(u):
        a,b,c = u
        pos = np.maximum(0.,np.sum(b*c,axis=0)**2/(.5+np.sum(b*b,axis=0)))
        residue = np.sqrt(np.maximum(0.,np.sum(c*c,axis=0)-pos)/46.)
        return residue+.30*np.sqrt((a*a).mean(0))+.17*np.sqrt((b*b).mean(0))
    coarse = np.zeros((5,5))
    for axis in range(2):
        val = energy(np.diff(proto,axis=2+axis))
        coarse.flat[boundary.take(np.arange(4),axis=axis)] += val
        coarse.flat[boundary.take(np.arange(1,5),axis=axis)] += val
    merit = coarse.ravel()@W[:,:81]
    distance = np.linalg.norm(ALL[:81,None]-ALL[None,:81],axis=2)
    ids = list(COARSE)
    # Limitar la concentración y preservar soporte aunque la región no se ilumine.
    merit = merit/(.1+merit.mean())+.2
    for j in range(24):
        ids.append(int(np.argmax(merit*np.min(distance[:,ids],axis=1))))
    assert len(set(ids))==49
    return np.array(ids)

def grids(x):
    return {'base25':COARSE,'fija49':IDS,'adaptativa49':select(x),'densa81':np.arange(81)}

def field(x,ids):
    # Derivada sobre vecinos físicos. Las aristas conservan su longitud en la cuadrícula.
    xy = ALL[ids]
    z = x[:,:,ids]
    pair = np.linalg.norm(xy[:,None]-xy[None],axis=2)
    i,j = np.where(np.triu((pair<=np.sort(pair,axis=1)[:,4:5]+1.e-6)|
                           (pair<=np.sort(pair,axis=1)[None,:,4]+1.e-6),1))
    d = xy[j]-xy[i]
    edges = (z[:,:,j]-z[:,:,i])/pair[i,j]
    # Peso de área por proximidad sobre un fondo fijo. Agrupar puntos no añade votos.
    cell = np.argmin(((ALL[:81,None]-xy[None])**2).sum(2),1)
    area = np.bincount(cell,minlength=len(xy))/81.
    return z,xy,edges,d,area

def vector(x,ids=None):
    # 46 muestras. Cambios lentos, cambios rápidos, retorno, relación con la luz.
    features = []
    def stats(curves):
        z = np.asarray(curves).reshape(-1,46)
        s = np.diff(z,axis=1)
        peaks = np.argmax(abs(s),1)
        features.extend([z[:,:3].mean(1),z[:,10:19].mean(1),z[:,21:32].mean(1),z[:,-7:].std(1),
             z.mean(1),z.std(1),np.ptp(z,axis=1),s.std(1),s.min(1),s.max(1),peaks/45.,
             np.abs(s).sum(1),np.maximum(s,0.).sum(1),np.abs(z[:,4:]-z[:,:-4]).mean(1)])
    if ids is None:
        series = x[:,:,COARSE].mean(2)
        stats(series)
        return np.concatenate(features)
    u,xy,edges,d,w = field(x,ids)
    series = u@w
    stats(series)
    center = np.linalg.norm(xy-.5,axis=1)<.32
    stats(u[:,:,center].mean(2)-u[:,:,~center].mean(2))
    stats(u.std(2))
    # Energía del gradiente y componente ortogonal al cambio de iluminación.
    def similarity(a,b):
        return np.sum(a*b,1)/np.sqrt((1.+np.sum(a*a,1))*(1.+np.sum(b*b,1)))
    a,b,c = edges
    p = (b*c).sum(1)/(1.+(b*b).sum(1))
    residual = c-p[:,None]*b
    stats(np.sqrt((edges*edges).mean(2)))
    stats([similarity(a,b),similarity(c,b),p,np.sqrt((residual**2).mean(1))])
    axis = np.linalg.pinv(d/np.linalg.norm(d,axis=1,keepdims=True))
    dirs = edges@axis.T
    stats([similarity(dirs[0],dirs[1]),similarity(dirs[1],dirs[2]),
           *np.linalg.norm(dirs,axis=2)])
    delta = np.diff(u,axis=1)
    amount = (u[:,:4].mean(1)-u[:,-4:].mean(1))
    path = abs(delta).sum(1)
    persistent = amount/(.5+path)
    stats(np.pad((delta<0).astype(float)@w,((0,0),(0,1)),mode='edge'))
    for z in (amount,persistent,path):
        features.extend([z.mean(1),z.std(1),np.median(z,1),np.percentile(z,20,axis=1)])
    return np.concatenate(features)

def dataset(k):
    with np.load(FOLDER/f'{k}.npz',allow_pickle=False) as q:
        u,a,b,ok,hand,slot,keys = (q[n] for n in ('u','a','b','ok','seed','slot','keys'))
    packet = {key:[] for key in GRIDS}
    for i in range(0,len(ok),48):
        sl = slice(i,i+48)
        for x in signals(u[sl],a[sl],b[sl]):
            packet['media'].append(vector(x))
            for key,ids in grids(x).items():
                packet[key].append(vector(x,ids))
    assert all(np.isfinite(v).all() for v in packet.values())
    np.savez(FOLDER/f'variables-{k}.npz',seed=hand,slot=slot,keys=keys,ok=ok,**packet)
    print(k,len(ok),len(packet['base25'][0]),flush=True)

if __name__=='__main__':
    import sys
    from banco57 import pool_init
    pool_init()
    for k in sys.argv[1:]:
        dataset(k)
