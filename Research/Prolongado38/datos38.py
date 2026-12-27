"""Contrastes ópticos por instante. No se recibe la duración de la maniobra."""
from pathlib import Path
import time
import numpy as np
from datos36 import TRAIN, examples
from banco38 import hands, curve
from observar38 import ROOT,AXIS

CORE = [6,7,8,11,12,13,16,17,18]
BANKS = (*TRAIN,'curso38')


def colors(x):
    # Dos mallas en el mismo sitio y falange proximal, distal y fondo.
    rgb = x[:,:,:261].reshape(len(x),x.shape[1],87,3).clip(.025,.98)
    z = np.log(rgb)
    shaft = np.median(z[:,:,50:68],2)
    far = np.median(z[:,:,77:86],2)
    # Compensar variaciones comunes sin extrapolar la señal del pulpejo.
    light = shaft[:,:,None]
    blocks = [shaft,far-shaft,z[:,:,86]-shaft,z[:,:,50:68].std(2),x[:,:,263:264]]
    for start in (0,25):
        local = z[:,:,start:start+25]
        a = local-light
        cr = a[:,:,:,1:]-a[:,:,:,:1]
        # Contrastes entre canales en luz lineal. La corrección de exposición
        # utiliza la luminancia proximal en cada instante.
        lin = np.exp(2.2*(local-light.mean(3,keepdims=True)).clip(-3.,1.))
        dif = lin[:,:,:,1:]-lin[:,:,:,:1]
        blocks.extend([a.mean(2),a[:,:,CORE].mean(2),a.std(2),cr.mean(2),cr.std(2),
                       cr.min(2),cr.max(2),dif.mean(2),dif.std(2),dif[:,:,CORE].mean(2),
                       a[:,:,:5].mean(2)-a[:,:,20:].mean(2),
                       a[:,:,::5].mean(2)-a[:,:,4::5].mean(2)])
    return np.concatenate(blocks,2).astype('f')*x[:,:,-1:]


def native():
    samples = []
    for scenes,records,values in hands('curso',wait=True):
        it = iter(values)
        for r,rec in zip(scenes,records,strict=True):
            if rec['reason']:
                continue
            x = next(it)
            assert rec['key']==r['key']
            samples.append((x,r['T'],curve(AXIS,r)))
    x,t,d = zip(*samples,strict=True)
    return np.stack(x),np.array(t,'f'),np.stack(d).astype('f')


def build(name):
    if name not in BANKS:
        raise ValueError(name)
    target = ROOT/'alumnos'/(name+'.npz')
    if target.is_file():
        return
    if name=='curso38':
        x,t,d = native()
    else:
        _,x,t,d = examples(name)
    # El reloj solo se enseña en curvas positivas. Se preserva el filtro negativo original.
    keep = t>0.
    x,t,d = x[keep],t[keep],d[keep]
    z = np.concatenate([colors(x[i:i+48]) for i in range(0,len(x),48)])
    assert np.isfinite(z).all()
    with target.with_suffix('.part').open('wb') as f:
        np.savez(f,z=z.astype('f2'),m=x[:,:,-1],t=t,d=d)
    target.with_suffix('.part').replace(target)
    print(name,len(x),int((t>10).sum()),int((t>12).sum()),flush=True)


if __name__=='__main__':
    (ROOT/'alumnos').mkdir(parents=True,exist_ok=True)
    for b in BANKS:
        build(b)
