"""Comprobar si la evidencia óptica avala cambiar el reloj en este archivo."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit


def optical(grid):
    # Energía del cambio de luminosidad dentro de la huella. Eliminar primero
    # el término común de exposición y luego comparar sitios del mismo dedo.
    z=grid[:,:,:261].reshape(len(grid),grid.shape[1],87,3)
    x=z[:,3:,:25,0]
    ref=np.median(z[:,3:,50:68,0],2)
    m=x.mean(2)-ref
    d=x-x.mean(2,keepdims=True)
    c=d-d.mean(1,keepdims=True)
    red=c.std(2)
    a=np.quantile(red,.9,axis=1)
    b=np.quantile(abs(np.diff(d,axis=1)).mean(2),.90,axis=1)
    change=np.quantile(abs(np.diff(ref,axis=1)),.8,axis=1)
    # Ninguna de estas cantidades requiere fps, semilla, resolución ni longitud real del MP4.
    return np.log(.002+np.column_stack([a,b,m.std(1),ref.std(1),change,red[:,20:].mean(1)]))


def inputs(q,x):
    times=x[:,:,:,0]
    old=q['clock']
    return np.column_stack([q['optics'],old,abs(old-q['prior']),times.mean((1,2))-old,
                            np.log(.05+times.std((1,2))),np.log(.05+q['radius']),q['strength']])


def train(z,old,updated,t):
    mu=z.mean(0)
    std=z.std(0).clip(.05)
    a=((z-mu)/std).clip(-3.,3.)
    def loss(w):
        gate=expit(a@w[:-1]+w[-1])
        err=old+gate*(updated-old)-t
        mae=np.sqrt(err**2+.055)
        kernel=np.exp(-.5*(err/.415)**2)
        penalty=.002*(w@w)
        return float((mae-.25*kernel).mean()+penalty)
    r=minimize(loss,np.zeros(a.shape[1]+1),method='BFGS',tol=1.e-6)
    if not np.isfinite(r.fun):
        raise RuntimeError('Calibración inválida')
    return dict(mean=mu.tolist(),std=std.tolist(),coeff=r.x.tolist())


def weight(z,params):
    values=((z-np.asarray(params['mean']))/np.asarray(params['std'])).clip(-3.,3.)
    c=np.asarray(params['coeff'])
    return expit(values@c[:-1]+c[-1])
