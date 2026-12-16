"""Cambios por parche de contacto a coordenadas fijas. Solo señales posretirada."""
import numpy as np
from representacion40 import CORE,OUTER

END = np.arange(2,92,dtype=float)*.40
N = len(END)
REGIONS = (list(CORE),list(OUTER),list(range(25)),list(range(25,50)),
           list(range(0,10)),list(range(15,25)),[i for i in range(25) if i%5<2],
           [i for i in range(25) if i%5>2],list(range(50,68)),list(range(68,86)))


def channels(rgb):
    p = np.log(np.clip(rgb,.025,.99))
    r = p[...,0]
    g = p[...,1]-r
    b = p[...,2]-r
    # El último contraste amortigua un cambio común de balance de blancos.
    return np.stack([r,g,b,g-.65*b],axis=-1)


def spatial(rgb,ref):
    # Las variaciones se forman ANTES de resumir cada región. Mantener el signo.
    p = channels(rgb)
    d = p-ref
    levels = [np.median(p[:,a],1) for a in REGIONS]
    changes = [np.median(d[:,a],1) for a in REGIONS]
    center,edge,field,tip,top,bottom,left,right,near,far = changes
    reg = d[:,:25]
    q = np.quantile(reg,[.20,.80],axis=1)
    rel = levels[2]-levels[8]
    return np.column_stack([levels[0],levels[2],levels[3],levels[8],rel,*changes,
               center-edge,field-tip,field-near,near-far,top-bottom,left-right,
               q[0],q[1],reg.std(1),p[:,:25].std(1),p[:,86]]).astype('f')


def photo(z):
    if not z:
        return None
    t = z['at']-z['m']['onset']
    valid = (z['support']>=.40)&(z['spread']<1.25)&np.isfinite(z['rgb']).all(axis=(1,2))
    early = valid&(t>=.49)&(t<=1.50)
    if early.sum()<5:
        return None
    ref = np.median(channels(z['rgb'][early]),0)
    f = spatial(z['rgb'],ref)
    # Cada bloque resume hasta 0,8 s de pasado. Liberar solo bloques completos.
    w = ((t<=END[:,None]+1.e-7)&(t>END[:,None]-.80+1.e-7)&valid).astype('f')
    n = w.sum(1)
    live = n>=4
    w /= n[:,None].clip(1.)
    x = w@f
    x[~live] = 0.
    return dict(x=x,mask=live,actual=w.astype(float)@t,m=z['m'])


def upto(p,tick):
    if p is None or tick<p['m']['at']:
        return np.array([],dtype=int)
    return np.flatnonzero(p['mask']&(END+p['m']['onset']<=tick+1.e-7))
