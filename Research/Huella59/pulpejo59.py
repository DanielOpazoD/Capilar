"""Canal posterior al movimiento. No recibe medidas de reposo ni metadatos del simulador."""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from reconstruir57 import reconstruct
from huella58 import optics
from campo58 import XY,INNER,edges,norm,orthogonal
from banco59 import ROOT,pool_init

def project(x,f,w):
    return (w*x*f).sum(-1)/(.5+(w*f*f).sum(-1))

def signals(a,b):
    if a.shape[1:]!=(46,86,3) or b.shape[1:]!=(46,7):
        raise ValueError('Falta el registro del pulpejo')
    rec = reconstruct(a,b)
    raw,clean,red = rec['raw'],rec['clean'],rec['red']
    absolute,r,g,diff = optics(a)
    # Separar una componente acromática solo allí donde hay gradiente de iluminación.
    gd,gl = edges(clean),edges(red)
    transverse,beta = orthogonal(gd,gl)
    tissue = clean-beta[:,:,None]*(red-red.mean(2,keepdims=True))
    corrected = absolute-(raw-clean)
    v = corrected-corrected.mean(2,keepdims=True)
    time = b[:,:,0]
    dt = time[:,1:2]-time[:,:1]
    def slope(x):
        return np.gradient(gaussian_filter1d(x,1.2,axis=1,mode='nearest'),axis=1)/dt[:,:,None]
    # Respuesta de cada punto y respuesta vecina. Preservar color absoluto y relativo.
    local = np.stack([clean,red,raw-clean,v,g-g.mean(2,keepdims=True),tissue,-slope(tissue)],3)
    early = np.median(tissue[:,:3],1,keepdims=True)
    scale = np.maximum(early.mean(2),1.5)
    w = 1./(1.+(red/6.)**2)
    common = [*b.transpose(2,0,1),rec['energy'],rec['sd'].mean(2),beta,norm(transverse),
          project(tissue,early,w),np.median(tissue,2)/scale,norm(diff)]
    for q in [tissue,raw,red,r,corrected,g]:
        center = q[:,:,INNER].mean(2)
        common.extend([center,q[:,:,~INNER].mean(2),q.std(2),np.median(q,2)])
    context = np.stack(common,2)
    if not np.isfinite(context).all() or not np.isfinite(local).all() or np.min(dt)<=0:
        raise ValueError('Secuencia no válida')
    return local.astype('f'),context.astype('f')

def historical(k):
    from banco58 import ROOT as SRC
    with np.load(SRC/f'visitas-{k}.npz') as v:
        a,b = v['a'],v['b']
    q = [signals(a[j:j+96],b[j:j+96]) for j in range(0,len(a),96)]
    x,c = map(np.concatenate,zip(*q))
    np.savez(ROOT/f'diseno-{k}.npz',x=x,c=c)
    print(k,x.shape,c.shape,flush=True)

if __name__=='__main__':
    pool_init()
    for k in sys.argv[1:] or ('55','56','57'):
        historical(k)
