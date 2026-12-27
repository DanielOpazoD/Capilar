"""Óptica posterior a la retirada. Ninguna muestra anterior interviene en el reloj."""
import numpy as np
from observar38 import AXIS

CORE = (6,7,8,11,12,13,16,17,18)
OUTER = (0,1,2,3,4,5,9,10,14,15,19,20,21,22,23,24)
ACTIVE, DONE, STALLED, EMPTY = range(4)
LABELS = ('activo','terminado','estancado','sin señal','indeterminado')


def state(d,previous,elapsed,control=False):
    if control:
        return EMPTY
    if d<=.10+1.e-8:
        return DONE
    return STALLED if elapsed>=2. and previous-d<=.01+1.e-8 else ACTIVE


def optics(x):
    # Cada instante se transforma de forma independiente. Ni la duración de la
    # grabación ni la cola de una vista más larga pueden modificar estas entradas.
    m = x[:,:,-1:]
    z = np.log(x[:,:,:261].reshape(len(x),len(AXIS),87,3).clip(.025,.99))
    near = np.median(z[:,:,50:68],2)
    shaft = np.median(z[:,:,68:86],2)
    foundation = near+.28*(shaft-near).clip(-.06,.06)
    fields = [near,shaft-near,z[:,:,86]-near,x[:,:,263:264]]
    for j in (0,25):
        v = z[:,:,j:j+25]
        p = v-foundation[:,:,None]
        ch = v[:,:,:,1:]-v[:,:,:,:1]
        core = np.mean(ch[:,:,CORE],2)
        edge = np.mean(ch[:,:,OUTER],2)
        chroma = ch-(foundation[:,:,None,1:]-foundation[:,:,None,:1])
        # El contraste G/R y B/R depende de pigmentación, exposición y brillo.
        # Separar el cambio central, la periferia y las dos mitades más y menos iluminadas.
        red = v[:,:,:,0]
        w = (red-red.mean(2,keepdims=True)).clip(-.45,.45)
        slope = (ch*w[:,:,:,None]).mean(2)/(.002+(w*w).mean(2)[:,:,None])
        linear = np.exp((p*2.2).clip(-4.,2.))
        diff = linear[:,:,:,1:]-linear[:,:,:,:1]
        fields.extend([p.mean(2),p.std(2),p[:,:,CORE].mean(2),ch.mean(2),ch.std(2),
                       chroma.mean(2),chroma.min(2),core,edge,core-edge,slope,
                       ch[:,:,:5].mean(2)-ch[:,:,20:].mean(2),
                       ch[:,:,::5].mean(2)-ch[:,:,4::5].mean(2),
                       diff.mean(2),diff.std(2),diff[:,:,CORE].mean(2)])
    return np.concatenate(fields,2).astype('f')*m
