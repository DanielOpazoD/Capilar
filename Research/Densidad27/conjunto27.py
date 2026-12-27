"""27C. Comparador físico conjunto de tiempo y color, sin acceso a etiquetas."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json
import sys
import numpy as np
from fisica import remaining
from optica27 import valid,center,density,INNER

# Dejar siempre una columna de separación entre ajuste, selección y comprobación.
def columns(*ids):
    return np.array([9*j+i for i in ids for j in range(4)])


FIT=columns(0,4,8)
SELECT=columns(2)
CHECK=columns(6)
GAMMAS=(2.2,1.,1.6,2.8,3.4,4.)
GRID=np.geomspace(.48,10.5,54)
SHAPES=np.array([0.,.75,.85,1.,1.35,1.7])
# Dirección de absorción aproximada. La geometría del color puede ser distinta según el sensor.
KAPPA=np.array([.18,1.,.97])


def flatten(v,w):
    return (v*w[:,None,None]).transpose(0,2,1).reshape(len(w)*3,-1)


def source_basis(x,y,motion):
    # x e y tienen 3N filas. Una sola carga por parche y por fuente de color.
    u,d,_=np.linalg.svd(x-motion@(motion.T@x),full_matrices=False)
    dim=min(4,int(np.sum(d>1.e-7)))
    q=np.column_stack([motion,u[:,:dim]])
    rss=np.sum(y*y)
    if rss<1.e-15:
        return motion,0,1.
    explained=np.sum((q.T@y)**2,axis=1)
    start=motion.shape[1]
    errors=(rss-np.r_[0.,np.cumsum(explained)][start:])/rss
    # Validación en la columna de selección. Penalizar modos adicionales.
    objective=np.maximum(0,errors)/(1.-np.arange(dim+1)/len(y))**2+.008*np.arange(dim+1)
    k=int(np.argmin(objective))
    return q[:,:start+k],k,float(objective[k])


def components(obs,smooth=False):
    t=obs['t']
    time=t>=.36
    t=t[time]
    tail=t>=t[-1]-1.4
    w=np.sqrt(np.clip(np.gradient(t),.001,.13))
    xy=center(obs['xy'][time]/float(obs['tip'][2]),tail)
    u,d,_=np.linalg.svd(w[:,None]*xy,full_matrices=False)
    motion=np.kron(u[:,d>1.e-6],np.eye(3))
    shaft,_,rest=density(obs['shaft'][time],tail)
    gain=center(np.median(shaft[:,FIT],axis=1),tail)
    v=shaft-gain[:,None]
    options=[]
    if smooth:
        # Filtro en segundos que respeta los intervalos irregulares del video.
        kernel=np.exp(-.5*((t[:,None]-t[None,:])/.24)**2)*w[None,:]**2
        kernel/=kernel.sum(axis=1,keepdims=True)
    for gamma in ((2.2,) if smooth else GAMMAS):
        light=np.exp(gamma*rest)*np.expm1(gamma*v)
        source=light[:,FIT]
        if smooth:
            source=(kernel@source.reshape(len(t),-1)).reshape(source.shape)
        q,k,score=source_basis(flatten(source,w),flatten(light[:,SELECT],w),motion)
        options.append((score,gamma,k,q))
    best=min(options,key=lambda a:a[0])
    if options[0][0]-best[0]<.01:
        best=options[0]
    loss,gamma,k,q=best
    y,ok,base=density(obs['aligned'][time],tail)
    base=np.exp(gamma*base)
    z=flatten(base*np.expm1(gamma*(y-gain[:,None])),w)
    keep=ok.all(-1).mean(0)>.94
    h=flatten(np.exp(gamma*rest[CHECK])*np.expm1(gamma*v[:,CHECK]),w)
    ratio=float(np.linalg.norm(h-q@(q.T@h))/max(np.linalg.norm(h),1.e-10))
    return dict(t=t,tail=tail,q=q,z=z,w=w,base=base,keep=keep,rank=k,
                gamma=gamma,loss=loss,held=ratio)


def profile(state):
    t,w,q=state['t'],state['w'],state['q']
    keep=state['keep']
    if sum(keep)<8 or sum(keep[INNER])<2:
        return {}
    base=state['base'][keep]
    z=state['z'][:,keep]
    residual=z-q@(q.T@z)
    rss=float(np.sum(residual**2))
    if rss<1.e-11:
        return {}
    b=remaining(t[:,None,None],GRID[None,:,None],SHAPES[None,None,:]).reshape(len(t),-1)
    r=residual.reshape(len(t),3,-1)
    modes=q.reshape(len(t),3,-1)
    best=None
    for strength in (.24,.56):
        # Sangre en luz aproximadamente lineal. Imponer el contraste verde-rojo
        # y ajustar sólo una amplitud no negativa por parche. Evitar construir
        # un tensor para cada pareja de tiempos, canales y regiones.
        num=0.
        den0=0.
        projected=0.
        for c,absorption in enumerate(KAPPA):
            f=w[:,None]*center(np.expm1(strength*absorption*b),state['tail'])
            num=num+(f.T@r[:,c])*base[:,c]
            den0=den0+np.sum(f*f,0)[:,None]*base[:,c]**2
            projected=projected+(f.T@modes[:,c])[:,:,None]*base[:,c]
        den=np.maximum(den0-np.sum(projected**2,axis=1),1.e-12)
        positive=np.maximum(0,num)
        energy=np.sum(positive**2/den,axis=1)
        i=int(np.argmax(energy))
        j=i//len(SHAPES)
        info=float(np.sum(den[i])/max(np.sum(den0[i]),1.e-12))
        amp=float(np.median(positive[i]/den[i])*strength)
        a=dict(fit=float(GRID[j]),explained=float(energy[i]/rss),information=info,amplitude=amp,
               shape=float(SHAPES[i%len(SHAPES)]),edge=bool(j in (0,len(GRID)-1)))
        if best is None or a['explained']>best['explained']:
            best=a
    return best


def spectral_support(s,p):
    # Para modos que tienen prácticamente el mismo reloj, comprobar cuánto
    # color de tejido queda fuera de la dirección del modo. No utilizar CHECK.
    if not s['rank']:
        return 1.
    base=np.median(s['base'][s['keep']],axis=0)*KAPPA
    base/=max(1.e-12,np.linalg.norm(base))
    v=center(remaining(s['t'],p['fit'],p['shape']),s['tail'])*s['w']
    v/=max(1.e-12,np.linalg.norm(v))
    support=1.
    for column in s['q'][:,-s['rank']:].T:
        u,_,b=np.linalg.svd(column.reshape(-1,3),full_matrices=False)
        if abs(u[:,0]@v)>.90:
            support=min(support,1.-float(b[0]@base)**2)
    return support


def analyze(obs,smooth=False):
    if not valid(obs):
        return {}
    state=components(obs,smooth)
    p=profile(state)
    out={k:state[k] for k in ('rank','gamma','loss','held')}
    if p:
        out.update(p)
        if smooth:
            out['colorInformation']=spectral_support(state,p)
            if out['colorInformation']<=.10:
                return out
        # Corte exploratorio fijo. Nunca reemplaza una salida de 27 o 27B.
        if (not p['edge'] and p['information']>.10 and p['explained']>=.45 and p['amplitude']>.035):
            out['joint']=p['fit']
    return out


def one(path):
    with np.load(path) as f:
        o=dict(f)
    return dict(analyze(o),key=path.stem,hash=str(o['digest']))


def run(z,split):
    paths=sorted((z/split/'cache').glob('*.npz'))
    if not paths:
        raise ValueError('Sin datos')
    with (z/(split+'-conjunto.jsonl')).open('x') as f,ProcessPoolExecutor(6) as pool:
        for p in pool.map(one,paths,chunksize=5):
            print(json.dumps(p,allow_nan=False),file=f)
    print(split,len(paths),flush=True)


if __name__=='__main__':
    for s in sys.argv[2:]:
        run(Path(sys.argv[1]),s)
