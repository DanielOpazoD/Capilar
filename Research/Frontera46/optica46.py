"""Rastro logarítmico anclado. Separar desde el origen la comprobación de reposo."""
import numpy as np
from optica45 import channels

def bands(rgb):
    # Tres ejes fotométricos. Cada referencia es longitudinalmente independiente.
    p = channels(rgb)[...,:3].astype('d')
    return np.stack([np.mean(p[...,a:b,:],axis=-2) for a,b in
                     ((0,25),(25,50),(50,68),(68,86))],-2)

def signal(z):
    if z is None:
        return None
    m = z['m']
    t = z['at']-m['onset']
    ok = (z['support']>=.4)&(z['spread']<1.25)&np.isfinite(z['rgb']).all(axis=(1,2))
    use = ok&(t>=.45)&(t<1.30)
    if use.sum()<5:
        return None
    # No normalizar por la meseta futura. Cada fila se forma con ese cuadro.
    p = bands(z['rgb'])
    start = np.median(p[use],axis=0)
    rel = p-start
    stat = np.column_stack([z['delta'],z['support'],z['spread']])
    return dict(m=m,t=t[ok],at=z['at'][ok],p=rel[ok],start=start,stat=stat[ok])

def check_rest(z,s):
    if s is None or 'rest' not in z or float(z['rest_support'])<.32:
        return None
    return s['start']-bands(z['rest'])


def contrasts(a):
    # Dos zonas del pulpejo, dos de la falange, promedio sin referencia y doble diferencia.
    core,tip,near,far = np.moveaxis(a,-2,0)
    mean = (core+tip)*.5
    return np.stack([core,tip,mean-near,mean-far,tip-.5*(near+far),mean],-2)


def bend(t,x):
    # Comparar modelos locales sin quiebre, o con una meseta de antigüedad
    # d. La estimación puede ser negativa o no tener evidencia de cambio.
    use = t>=-7.5
    t,x = t[use],x[use]
    d = np.arange(0.,5.51,.25)
    h = np.minimum(t[None,:]+d[:,None],0.)
    h -= h.mean(1,keepdims=True)
    x = x-x.mean(0)
    power = np.mean(x*x,0)
    dot = h@x/len(x)
    den = np.mean(h*h,1)[:,None]+1.e-6
    err = power-np.minimum(0.,dot)**2/den
    q = err.argmin(0)
    choose = (q,np.arange(len(q)))
    quality = (err[0]-err[choose])/(power+1.e-6)
    return np.r_[d[q],quality,err[choose],(dot/den)[choose],power]


def encode(s,ref,v,vs):
    from pausa45 import evidence
    at = v['at']
    if s is None or at<s['m']['at']:
        return
    n = np.searchsorted(s['at'],at+1.e-7,'right')
    t = s['at'][:n]-at
    if n<32 or t[-1]<-.3 or (t> -2.).sum()<12:
        return
    p = s['p'][:n]
    # El reloj solamente recibe diferencias posteriores a la retirada.
    h = contrasts(p)
    y = h[:,:,2]+.35*h[:,:,1]
    a = -np.mean(y[-10:],axis=0)
    x = (y+a)/np.maximum(a,.045)
    age = at-s['m']['onset']
    cols = [evidence(v,vs),a,[age,age-v['t']],bend(t,x[:,[0,1,2,3]])]
    edges = np.array([0.,.65,1.4,2.2,3.,4.,5.2,6.5,8.,10.,12.])
    # Cada intervalo contiene exclusivamente el prefijo. Los huecos se distinguen de mesetas.
    ix = (t[None,:]>-edges[1:,None])&(t[None,:]<=-edges[:-1,None]+1.e-7)
    means = ix/ix.sum(1,keepdims=True).clip(1)
    tail = means@x
    cols += [tail.ravel(),np.diff(tail,axis=0).mean(axis=1),
             x[-15:].std(0),s['stat'][n-20:n].std(0)]
    # Progreso a escala de la trayectoria observada y dispersión en cada región.
    grid = np.linspace(.12,.9,9)
    weights = np.maximum(0.,1.-np.abs(t[None,:]-(grid[:,None]-1.)*age)/.7)
    fraction = weights@x/weights.sum(1,keepdims=True).clip(1)
    cols += [fraction[:,[0,2,4]].ravel(),np.diff(fraction.mean(axis=1))]
    clock = np.concatenate(cols)
    if ref is None:
        return clock,None
    # Veto separado. Comparar la foto inicial con el MISMO parche en el video.
    r = contrasts(ref)[:,1:]
    denom = np.maximum(r[:,1],.035)
    g = np.clip(r,0,.25)
    check = [r.ravel()]
    for mask in (t>-.75,t>-1.6,(t>-3.2)&(t<=-1.6)):
        end = np.median(h[mask,:,1:],axis=0) if mask.any() else np.zeros_like(r)
        diff = r+end
        ratio = diff[:,1]/denom
        proj = (diff*g).sum(1)/(r*g).sum(1).clip(.0025)
        check.extend([ratio,proj,diff.ravel(),[np.median(ratio),np.median(proj),
                                               np.std(proj),np.std(ratio)]])
    return clock,np.concatenate(check)
