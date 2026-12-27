"""Densidad óptica aparente relativa. Las entradas son observaciones registradas."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import interp1d
from campo26 import valid

FIT=np.arange(18)         # dos filas proximales, 1,36 y 1,79 radios
CHECK=np.arange(27,36)    # cuarta fila, a 2,62 radios. Tercera como separación.
INNER=np.array([6,7,8,11,12,13,16,17,18])
OUTER=np.setdiff1d(np.arange(25),INNER)
AXIS=np.arange(201)/16.


def center(x,tail):
    return x-np.mean(x[tail],axis=0)


def density(rgb,tail):
    """D_reposo − D(t). La base natural sólo fija la escala."""
    v=np.asarray(rgb,dtype=float)/255.
    if not np.isfinite(v).all():
        raise ValueError('Color no finito')
    valid=(v>.055)&(v<.96)
    log=np.log(np.clip(v,.055,.96))
    rest=np.mean(log[tail],axis=0)
    return log-rest,valid,rest


def time_basis(t,tail,local,xy,dt):
    # Base estimada sólo en testigos y desplazamiento. Evitar direcciones
    # accidentales en escenas sin variación.
    field=local.reshape(len(t),-1)*np.sqrt(dt[:,None])
    u,s,_=np.linalg.svd(field,full_matrices=False)
    k=min(4,int(np.count_nonzero((s*s>.05*np.sum(s*s))&(s>.012))))
    stable=u[:,:k]/np.sqrt(dt[:,None])
    motion=center(xy,tail)
    block=np.column_stack([stable,motion,np.maximum(0.,1.-t/.36)])
    basis,values,_=np.linalg.svd(block*np.sqrt(dt[:,None]),full_matrices=False)
    return basis[:,values>1.e-6]


def decompose(obs,reference=True):
    if not valid(obs):
        raise ValueError('Registro temporal insuficiente')
    t=obs['t']
    tail=t>=t[-1]-1.4
    dt=np.clip(np.gradient(t),.001,.13)
    y,ok,base=density(obs['aligned'],tail)
    witness,usable,_=density(obs['shaft'][:,FIT],tail)
    # Para cada canal e instante ignorar la saturación al calcular la mediana.
    # Si no hay tres sitios fiables se retiene la mediana recortada.
    order=np.sort(np.where(usable,witness,np.inf),axis=1)
    count=usable.sum(axis=1)
    def at(i):
        return np.take_along_axis(order,i[:,None,:],axis=1)[:,0]
    med=.5*(at(np.maximum(0,(count-1)//2))+at(count//2))
    gain=center(np.where(count>=3,med,np.median(witness,axis=1)),tail)
    pos=obs['xy']/float(obs['tip'][2])
    if not reference:
        witness=np.zeros_like(witness)
        gain=np.zeros_like(gain)
    w=witness-gain[:,None]
    delta=y-gain[:,None]
    q=time_basis(t,tail,w,pos,dt)
    norm=np.sqrt(dt)[:,None]
    def residual(field):
        z=field.reshape(len(t),-1)*norm
        out=z-q@(q.T@z)
        return (out/norm).reshape(field.shape)
    return dict(t=t,tail=tail,dt=dt,raw=y,gain=gain,y=delta,ok=ok,base=base,local=w,
                q=q,residual=residual(delta),motion=center(pos,tail),support=count)


def audit_reference(obs,state):
    """El testigo de comprobación no interviene en las características para la red."""
    y,ok,_=density(obs['shaft'][:,CHECK],state['tail'])
    v=y-state['gain'][:,None]
    q=state['q']
    w=np.sqrt(state['dt'])[:,None]
    z=w*v.reshape(len(y),-1)
    left=((z-q@(q.T@z))/w).reshape(y.shape)
    def rms(signal):
        return float(np.sqrt(np.mean(signal[ok]**2))) if ok.any() else None
    return dict(initial=rms(y),gain=rms(v),remaining=rms(left),
                usable=float(ok.mean()),rank=int(q.shape[1]))


def chromatic(y,logrest):
    # En log RGB, sombreado y brillo neutro tienen direcciones locales
    # aproximadas 1 e I_reposo^(-1). La normal es ortogonal a ambas.
    inverse=np.exp(-2.2*logrest)
    normal=np.cross(np.ones_like(inverse),inverse)
    normal*=np.where(normal[:,1:2]<0.,-1.,1.)
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),.12)
    return np.sum(y*normal,axis=-1)


def pool(x):
    # Cada parche sigue al pulpejo. Se conserva la heterogeneidad espacial.
    quantiles=np.quantile(x,[.18,.50,.82],axis=1).T
    return np.column_stack([quantiles,x.mean(1),x.std(1),
                            x[:,INNER].mean(1)-x[:,OUTER].mean(1)])


def encode(s):
    t,tail=s['t'],s['tail']
    parts=[]
    for y in (s['y'],s['residual']):
        r,g,b=y.transpose(2,0,1)
        parts.extend([pool(g-r),pool(b-r),pool(chromatic(y,s['base'])),pool(r),
                      pool(g),y[:,INNER].mean(1),y[:,OUTER].mean(1)])
    # Movimiento y luz quedan explícitos para detectar una señal colineal.
    w=s['local']
    parts.extend([s['gain'],w.std(1),w.max(1),s['motion'],s['ok'].mean(1)])
    # Diferencia logarítmica entre columnas homólogas de pulpejo y falange.
    ref=w.reshape(len(t),2,9,3).mean(axis=1)[:,2:7]
    contrast=s['y'].reshape(len(t),5,5,3).mean(axis=1)-ref
    parts.extend([contrast.mean(1),contrast.std(1)])
    z=center(gaussian_filter1d(np.column_stack(parts),.64,axis=0),tail)
    return interp1d(t,z,axis=0,bounds_error=False,fill_value=(z[0],z[-1]))(AXIS).astype('f')
