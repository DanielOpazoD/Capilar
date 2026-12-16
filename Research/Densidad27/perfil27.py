"""Referencia física sin entrenamiento y auditoría fuera de muestra."""
import numpy as np
from optica27 import density,center,chromatic,CHECK,INNER
from fisica import remaining

GRID=np.geomspace(.42,11.,91)
SHAPES=np.array([.7,.85,1.,1.3,1.65,1.9,0.])


def cross_reference(obs,s,series=False):
    """Fila no usada por la red. Cargas ajustadas en los otros bloques temporales."""
    y,ok,_=density(obs['shaft'][:,CHECK],s['tail'])
    raw=y.reshape(len(y),-1)
    clean=(y-s['gain'][:,None]).reshape(len(y),-1)
    q=s['q']/np.sqrt(s['dt'])[:,None]
    # Cada bloque de 0,5 s se predice con los otros tres turnos.
    fold=np.floor(s['t']*2).astype(int)%4
    pred=np.zeros_like(clean)
    for i in range(4):
        fit=fold!=i
        a=q[fit]*np.sqrt(s['dt'][fit,None])
        b=clean[fit]*np.sqrt(s['dt'][fit,None])
        coeff=np.linalg.solve(a.T@a+.08*np.eye(a.shape[1]),a.T@b)
        pred[~fit]=q[~fit]@coeff
    if series:
        mask=ok.reshape(raw.shape)
        return [np.sqrt(np.sum(x*x*mask,axis=1)/np.maximum(mask.sum(axis=1),1)) for x in (raw,clean-pred)]
    def rms(x):
        return float(np.sqrt(np.mean(x[ok.reshape(x.shape)]**2))) if ok.any() else None
    return [rms(z) for z in (raw,clean,clean-pred)]


def profile(s):
    """Proyección variable con pesos por tiempo, máscara y amplitud no negativa."""
    t,y,tail=s['t'],s['y'],s['tail']
    # Contraste verde-rojo más una dirección ortogonal a sombreado y brillo.
    z=chromatic(y,s['base'])
    signals=np.column_stack([y[:,:,1]-y[:,:,0],z])
    ok=s['ok']
    mask=np.column_stack([ok[:,:,:2].all(-1),ok.all(-1)])
    # Censura de muestras extremas y del tramo oculto por la salida.
    mask &= (t[:,None]>=.30)
    keep=(mask.mean(axis=0)>.70)&(mask[t<1.2].sum(axis=0)>=3)
    if keep.sum()<8:
        return {}
    signals=signals[:,keep]
    mask=mask[:,keep]
    w=np.sqrt(s['dt'])[:,None]
    theta=remaining(t[:,None,None],GRID[None,:,None],SHAPES[None,None,:])
    B=w*center(theta.reshape(len(t),-1),tail)
    Y=w*signals
    q=s['q']
    cost=np.zeros(B.shape[1])
    score0=0.
    support=[]
    masks,idx=np.unique(mask.T,return_inverse=True,axis=0)
    # Pesos de color y fiabilidad a partir de la variación al final.
    sigma=np.maximum(.006,np.std(signals[tail],axis=0))
    for j,usable in enumerate(masks):
        sel=idx==j
        x=B[usable]
        f=Y[usable][:,sel]/sigma[sel]
        h=q[usable]
        matrix=np.linalg.solve(h.T@h+.008*np.eye(h.shape[1]),h.T)
        den=np.sum(x*x,axis=0)
        H=h.T@x
        d=np.maximum(1.e-12,den-np.sum(H*(matrix@x),axis=0))
        r=f-h@(matrix@f)
        pos=np.maximum(0.,x.T@r)
        power=np.sum(pos**2,axis=1)/d
        cost+=power
        score0+=np.sum(f*r)
        support.append((d/np.maximum(den,1.e-12),int(sel.sum())))
    if score0<1.e-7:
        return {}
    curve=cost.reshape(len(GRID),len(SHAPES))
    i,j=np.unravel_index(curve.argmax(),curve.shape)
    info=sum(v[i*len(SHAPES)+j]*n for v,n in support)/keep.sum()
    t90=GRID[i]
    if 0<i<len(GRID)-1:
        a,b,c=curve[i-1:i+2,j]
        if a-2*b+c<0:
            t90*=np.exp(np.log(GRID[1]/GRID[0])*.5*(a-c)/(a-2*b+c))
    explained=float(cost.max()/score0)
    # Candidato interno. El perfil no certifica por sí solo la presencia de sangre.
    return dict(fit=float(t90),index=int(i),shape=float(SHAPES[j]),information=float(info),
                explained=explained,n=int(keep.sum()))


def diagnostic(s):
    p=profile(s)
    if not p or p['index'] in (0,len(GRID)-1) or p['information']<.08 or p['explained']<.4:
        return None
    return p['fit']


def restricted(s):
    """Perfil de color sobre parches con evidencia diferencial verde-rojo.

    Selección fija antes del ajuste. La subbase de iluminación no se proyecta
    de nuevo sobre la señal si puede tener la misma cinética que la sangre.
    """
    t,y,ok=s['t'],s['y'],s['ok']
    a=(t>=max(.30,t[0]))&(t<max(.30,t[0])+.48)
    if a.sum()<3:
        return {}
    red,green,blue=np.median(y[a],axis=0).T
    mask=((green-red>.018)&(blue-red>.006)&(red<.41*green)
          &(np.mean(ok[a,:,:2],axis=(0,2))>=.75))
    if mask.sum()<8 or np.sum(mask[INNER])<2:
        return {}
    # No utilizar el brillo de otras regiones para inferir el tiempo de esta señal.
    z=dict(s,ok=ok&mask[None,:,None],q=np.empty((len(t),0)))
    p=profile(z)
    if p and p['explained']>=.48 and p['index'] not in (0,len(GRID)-1):
        return dict(optical=p['fit'],kept=int(mask.sum()),fraction=p['explained'])
    return {}


def summary(s):
    return dict(profile(s),**restricted(s))
