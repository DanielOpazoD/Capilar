"""Contrastes ópticos a dos lecturas por segundo, con una región temporal fija."""
import numpy as np
from optica46 import signal,contrasts,check_rest

TICKS = np.arange(.5,40.,.5)
LAGS = (2,4,8)  # número de semisegundos
SITES = ('contacto','punta','proximal','distal')

def color(h):
    # Regreso al rojo con signo positivo. Dos observaciones del pulpejo
    # y dos diferencias frente a zonas diferentes de la falange.
    q = h[...,:4,2]+.45*h[...,:4,1]
    return -100.*q

def shift(x,n):
    return np.concatenate((np.zeros_like(x[:n]),x[:-n]),axis=0)

def packet(z,end):
    s = signal(z)
    if not s:
        return None
    m = s['m']
    a = TICKS-m['onset']
    lag = TICKS[:,None]-s['at'][None,:]
    use = (lag>=-1.e-7)&(lag<.70-1.e-7)
    count = use.sum(1)
    live = (a>=1.35)&(count>=4)&(TICKS<=end+1.e-7)&(np.where(use,lag,99.).min(1)<.26)
    issued = live&(TICKS>=m['at'])
    if not issued.any():
        return None
    # El ancla anatómica se conoce en m.at. Los cuadros previos pueden
    # reconstruir la historia, pero nunca originan pronósticos públicos.
    w = use/count[:,None].clip(1)
    p = contrasts(s['p'])
    raw = color(p)
    h = np.einsum('ij,jkl->ikl',w,p)
    u = color(h)
    st = np.sqrt(np.maximum(0.,np.einsum('ij,jk->ik',w,raw**2)-u**2))
    stat = np.einsum('ij,jk->ik',w,s['stat'])
    x = [u/12.,h[:,:4,:].reshape(len(a),-1)*7.,st,
         stat/np.array([3,3,1,1]),a[:,None]/12.,np.minimum(a,5.)[:,None]/5.,
         live[:,None],issued[:,None]]
    for n in (1,2,4,8,16):
        good = live&shift(live,n)
        x.extend([(u-shift(u,n))*good[:,None]/max(1.,n*.35),good[:,None]])
    x = np.column_stack(x)
    x[~live] = 0.
    u[~live] = 0.
    ref = check_rest(z,s)
    # Señal separada. Solo puede vetar una propuesta, nunca alimentar los relojes.
    veto = np.zeros((len(TICKS),24))
    if ref is not None:
        b = contrasts(ref)[:4]
        start = b[:,1:]
        difference = h[:,:4,1:]+start
        weight = np.clip(start,0.,.25)
        ratio = (difference*weight).sum(2)/(weight*start).sum(1).clip(.002)
        vst = np.column_stack([np.broadcast_to(start.ravel(),(len(a),8))*6.,
                    difference.reshape(len(a),-1)*40.,ratio*6.,difference[:,:,1]/start[:,1].clip(.035)*6.])
        veto[live] = vst[live]
    return dict(x=x.clip(-5.,5.).astype('f'),y=u.astype('f'),guard=veto.clip(-6.,6.).astype('f'),
                live=live,issued=issued,has=ref is not None,m=m)
