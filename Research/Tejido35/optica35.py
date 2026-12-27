"""Separar variación común de la cámara, luz aditiva local y absorción candidata.

La linealización y la dirección espectral son aproximaciones. No se proporciona al
lector la gamma, el color del foco ni la posición verdadera de la escena.
"""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from campos35 import ROOT,AXIS,read

Y,X=np.mgrid[-1:1:5j,-1:1:5j].astype('f')
COORD=np.tile(np.c_[X.ravel(),Y.ravel()],(2,1))
R2=(COORD**2).sum(1)
CORE=np.exp(-1.7*R2)[None,None,:]
SIDE=(.18+R2)[None,None,:]
T=AXIS[None,:,None]
MODES=('color','tejido')


def average(z,w):
    return (z*w).sum(2)/w.sum(2).clip(1.e-5)


def spectral(lin,base,mask,unclipped):
    # Un desplazamiento grande, local y rápido en R permite estimar el color del
    # foco. Se regulariza hacia un iluminante neutro cuando falta esta evidencia.
    dif=np.diff(lin,axis=1)
    dif-=dif.mean(2,keepdims=True)
    dr=dif[:,:,:,0]
    w=(mask[:,1:]*mask[:,:-1]*unclipped[:,1:]*unclipped[:,:-1])*np.clip((abs(dr)-.006)/.035,0.,1.)
    def slope(channel):
        # Solo se utilizan diferencias coherentes y no dominadas por compresión.
        a=dif[:,:,:,channel]
        u=w*(dr*a>0.)
        return ((.065+(dr*a*u).sum((1,2)))/(.065+(dr*dr*u).sum((1,2)))).clip(.62,1.50)[:,None,None]
    green,blue=slope(1),slope(2)
    # Dos vectores en RGB lineal relativo. La componente difusa tiene una
    # respuesta roja débil y una razón G/B próxima a uno. La componente
    # especular es aditiva antes de dividir por la referencia de cada punto.
    delta=(lin-base)/base.clip(.013)
    r,g,b=np.moveaxis(delta,3,0)
    k=base[:,:,:,0]
    l=green*k/base[:,:,:,1].clip(.018)
    m=blue*k/base[:,:,:,2].clip(.018)
    u=l.clip(.55,6.)
    v=m.clip(.7,12.)
    # Ajuste regularizado de dos coeficientes por zona e instante, menor
    # confianza en azul oscuro. Conservar el residuo si el ajuste es malo.
    wb=np.clip(base[:,:,:,2]*9.,.10,.75)
    rho=.14
    aa=1.+rho*rho+wb
    ab=rho+u+wb*v
    bb=1.+u*u+wb*v*v
    at=r*rho+g+wb*b
    bt=r+u*g+wb*v*b
    det=(aa*bb-ab*ab)
    denom=det+.018*aa*bb
    diff=(at*bb-ab*bt)/denom
    shine=(bt*aa-ab*at)/denom
    residual=np.sqrt((r-rho*diff-shine)**2+(g-diff-u*shine)**2+wb*(b-diff-v*shine)**2)
    # Dos contrastes independientes de una componente blanca aditiva ideal.
    a=(g-l*r).clip(-1.,2.)
    b=(b-m*r).clip(-1.,2.)
    return diff.clip(-1.2,2.5),shine.clip(-.6,2.),residual.clip(0.,1.),a,b,(det/(aa*bb))


def corrected(x,end):
    z=np.log(x[:,:,:261].reshape(len(x),len(AXIS),87,3).clip(.025,.99))
    valid=x[:,:,-1:]*(T<=end)
    duration=(T*valid).max(1,keepdims=True)
    late=valid*(T>=duration-1.95)
    if (late.sum(1)==0).any():
        raise ValueError('Cola no observada')
    # La referencia temporal es exclusivamente posterior a la retirada.
    tail=(z*late[...,None]).sum(1,keepdims=True)/late.sum(1,keepdims=True)[...,None]
    change=z-tail
    proximal=np.median(change[:,:,50:68],2)
    far=np.median(change[:,:,77:86],2)
    back=change[:,:,86]
    # Limitar la influencia del fondo cuando se mueve respecto del tejido.
    ref=proximal+.32*np.clip(far-proximal,-.040,.040)+.14*np.clip(back-proximal,-.030,.030)
    light=change[:,:,:50]-ref[:,:,None]
    base=tail[:,:,:50]
    return z,valid,change,proximal,far,back,ref,light,base


def encode(x,mode='tejido',end=21.3,diagnostics=False):
    if mode not in MODES:
        raise ValueError('Vista desconocida')
    z,valid,change,proximal,far,back,ref,light,base=corrected(x,end)
    dr,dg,db=np.moveaxis(light,3,0)
    h=dg-dr
    k=db-dr
    out=[ref,far-proximal,back-proximal,change[:,:,50:68].std(2),x[:,:,261:264],valid]
    def add(*cols):
        out.append(np.stack(cols,2))
    def expand(a):
        return np.broadcast_to(a,(len(x),len(AXIS),a.shape[2]))
    core=CORE*np.array([1.]*25+[.55]*25,dtype='f')
    register=(np.arange(50)<25)[None,None]
    # Ambos brazos ven las mismas mallas, calidad, referencia, color y movimiento.
    out.append(expand(base.mean(2)))
    out.append(expand(base.std(2)))
    for weights in [core*register,core*~register,SIDE]:
        add(*(average(m,weights) for m in (dr,dg,db,h,k)))
    add(h.std(2),k.std(2),dr.std(2),h.min(2),h.max(2))
    if mode=='tejido':
        lin=np.exp(2.2*(light+base).clip(-4.,.1))
        rest=np.exp(2.2*base)
        unclipped=(z[:,:,:50].max(3)<np.log(.94)).astype('f')
        diff,glare,err,a,b,rank=spectral(lin,rest,valid,unclipped)
        # Bajar el peso del borde y de focos que cambian de lugar. Segunda vía
        # con pesos fijos para no depender de una selección tardía de píxeles.
        fixed=core*(.18+rank)
        active=unclipped*fixed/(1.+(abs(glare)/.10)**2+(err/.065)**2)
        hidden=np.maximum(glare,0.)
    else:
        diff,glare,err,a,b=h,dr,abs(k-h),dg,db
        fixed=core
        active=core/(1.+(abs(dr)/.13)**2)
        hidden=np.maximum(dr,0.)
    for weights in [fixed,active]:
        add(*(average(m,weights) for m in (diff,glare,err,a,b,h,k)))
    add(*(average(m,SIDE) for m in (diff,glare,err,a,b)))
    add(diff.std(2),glare.std(2),err.mean(2),hidden.max(2),hidden.mean(2),
        (active.sum(2)/fixed.sum(2)),average(diff,active*register),average(diff,active*~register))
    # Las comparaciones con la amplitud temprana no cambian el cero temporal.
    # Las máscaras evitan que el relleno de huecos difunda hacia datos visibles.
    early=(T>=.5)*(T<=1.45)*valid
    early=np.where(early.sum(1,keepdims=True)>0.,early,valid*(valid.cumsum(1)<=4))
    primary=np.stack([average(m,w) for m,w in [(h,fixed),(diff,fixed),(diff,active),
                                              (a,active),(k,active)]],2)
    def smooth(sig):
        return (gaussian_filter1d(primary*valid,sig,axis=1,mode='nearest')/
                gaussian_filter1d(valid,sig,axis=1,mode='nearest').clip(1.e-5))
    low=smooth(2.25)
    top=(primary*early).sum(1,keepdims=True)/early.sum(1,keepdims=True).clip(1.)
    scaled=(low/top.clip(.05)).clip(-1.,2.)
    out.extend([low,scaled,np.log(.03+np.maximum(scaled,0.)),expand(top),np.gradient(low,axis=1),primary-smooth(1.15)])
    z=np.concatenate(out,2).astype('f')
    z=np.where(valid>0,z,0.)
    if not np.isfinite(z).all():
        raise ValueError('Representación no finita')
    if diagnostics:
        return z,dict(seen=valid[:,:,0],color=primary[:,:,0],tissue=primary[:,:,2],
                      glare=average(hidden,core),support=active.sum(2)/fixed.sum(2),
                      residual=average(err,core))
    return z


def process(bank):
    keys,hashes,x=read(bank)
    folder=ROOT/'optica'
    folder.mkdir(exist_ok=True)
    for mode in MODES:
        y=np.concatenate([encode(g,mode) for g in np.array_split(x,(len(x)+47)//48)])
        file=folder/(bank+'-'+mode+'.npz')
        with file.with_suffix('.part').open('wb') as f:
            np.savez(f,keys=keys,hashes=hashes,z=y,mask=x[:,:,-1])
        file.with_suffix('.part').replace(file)
        print(bank,mode,y.shape,flush=True)


if __name__=='__main__':
    for bank in sys.argv[1:]:
        process(bank)
