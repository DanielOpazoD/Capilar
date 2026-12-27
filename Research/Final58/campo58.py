"""Historia del contraste y del campo de 40 aristas. Ningún color de reposo llega al reloj."""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from reconstruir57 import reconstruct
from espectro57 import centered
from banco58 import ROOT,pool_init
from datos55 import data
from objetivos56 import SETS

GRID = np.arange(25).reshape(5,5)
I = np.r_[GRID[:,:-1].ravel(),GRID[:-1].ravel()]
J = np.r_[GRID[:,1:].ravel(),GRID[1:].ravel()]
X,Y = np.meshgrid(np.linspace(-1.,1.,5,dtype='f'),np.linspace(-1.,1.,5,dtype='f'))
XY = np.column_stack([X.ravel(),Y.ravel()])
INNER = np.linalg.norm(XY,axis=1)<.88
def edges(z):
    return z[:,:,J]-z[:,:,I]

def norm(z):
    return np.sqrt(np.mean(z*z,2))

def dot(x,y):
    return np.mean(x*y,2)

def cos(x,y):
    return dot(x,y)/np.sqrt((.12+dot(x,x))*(.12+dot(y,y)))

def orthogonal(x,y):
    beta = dot(x,y)/(.36+dot(y,y))
    return x-beta[:,:,None]*y,beta

def radial(z):
    return z[:,:,INNER].mean(2)-z[:,:,~INNER].mean(2)

def vector(z):
    return z@XY/12.5

def distance(z):
    return np.sqrt(np.sum(z*z,axis=2))

def curvature(z):
    a = z.reshape(len(z),46,5,5)
    q = a[:,:,1:-1,1:-1]
    lap = a[:,:,2:,1:-1]+a[:,:,:-2,1:-1]+a[:,:,1:-1,:-2]+a[:,:,1:-1,2:]-4*q
    return lap.reshape(len(z),46,9)

def sequence(a,b):
    result = reconstruct(a,b)
    x,raw = result['clean'],result['raw']
    # Una referencia de falange por canal, conservando las diferencias entre zonas.
    rgb = np.log((a.astype('f')/65535.).clip(.025,.98))
    t = centered(rgb)
    u = np.median(t[:,:,50:68],2)
    v = np.median(t[:,:,68:86],2)
    lum = 100.*gaussian_filter1d((t[:,:,:25]-.5*(u+v)[:,:,None]).mean(3),.90,axis=1,mode='nearest')
    h = rgb[:,:,:25]
    absolute = 100.*(h[:,:,:,2]+.45*h[:,:,:,1]-1.45*h[:,:,:,0])
    others = 100.*(t[:,:,25:50,2]+.45*t[:,:,25:50,1]-1.45*t[:,:,25:50,0])
    dt = b[:,1:2,0]-b[:,:1,0]
    def rate(q):
        return np.gradient(gaussian_filter1d(q,1.,axis=1,mode='nearest'),axis=1)/dt.reshape(-1,1,*([1]*(q.ndim-2)))
    # Mismo prefijo, corrección de luz, tiempo y variables de adquisición en ambos brazos.
    mean = x.mean(2)
    light = lum.mean(2)
    amp = mean[:,:3].mean(1,keepdims=True).clip(1.5)
    p = mean/amp
    velocity = -rate(p)
    base = [*b.transpose(2,0,1),mean,raw.mean(2),light,p,velocity,rate(velocity),
           -rate(mean),rate(light),result['energy'],result['sd'].mean(2)]
    # Gradiente de color transversal al de iluminación y transporte del déficit.
    g,gl = edges(x),edges(lum)
    transverse,beta = orthogonal(g,gl)
    u0 = transverse[:,:4].mean(1,keepdims=True)
    projection = dot(transverse,u0)/(.4+dot(u0,u0))
    field = x-beta[:,:,None]*(lum-light[:,:,None])
    speed = -rate(field)
    f0 = field[:,:4].mean(1,keepdims=True)
    # Consenso robusto entre centro y periferia, sin normalizar parches débiles por cero.
    frac = field/np.maximum(.40*amp[:,:,None]+.60*f0,1.50)
    active = -rate(frac)
    lap = curvature(field)
    gradient = norm(transverse)
    radial_gap = radial(field)
    # Corrección de contraste espacial estático. No centrar esta rama en la cola.
    dc = gaussian_filter1d(absolute,1.15,axis=1,mode='nearest')-(raw-x)
    dg = edges(dc)
    static,coef = orthogonal(dg,edges(100.*h[:,:,:,0]))
    vv = vector(field)
    speed_edges = edges(speed)
    features = [norm(g),norm(gl),cos(g,gl),beta,gradient,gradient/amp,rate(gradient),rate(rate(gradient)),
         projection,cos(transverse,u0),rate(projection),norm(speed_edges),cos(speed_edges,u0),
         norm(lap),lap.mean(2),rate(lap.mean(2)),radial_gap,rate(radial_gap),radial_gap/amp,
         distance(vv),distance(rate(vv)),cos(vv,vv[:,:4].mean(1,keepdims=True)),
         norm(static),cos(static,u0),dot(static,u0)/(.4+dot(u0,u0)),coef,radial(dc),
         norm(edges(others)),radial(others),field.std(2),speed.std(2),np.median(speed,2),
         frac.std(2),np.median(frac,2),(frac>.10).mean(2),(active>.04).mean(2),
         (active<-.04).mean(2),active.std(2),np.median(active,2),radial(active),
         cos(speed,f0),cos(edges(raw),gl),cos(edges(rate(lum)),speed_edges),norm(u-v)*100.,
         dot(field,f0)/(.5+dot(f0,f0)),norm(field-p[:,:,None]*f0)]
    seq = np.stack(base+features,axis=2).astype('f')
    if not np.isfinite(seq).all():
        raise ValueError('Campo no finito')
    return seq

MEAN = 15
def build(k):
    if k in SETS:
        a,b,_ = data(k)
    else:
        with np.load(ROOT/f'visitas-{k}.npz') as f:
            a,b = f['a'],f['b']
    out = np.concatenate([sequence(a[j:j+96],b[j:j+96]) for j in range(0,len(a),96)])
    np.save(ROOT/f'secuencia-{k}.npy',out)
    print(k,out.shape,flush=True)

if __name__=='__main__':
    pool_init()
    for k in (sys.argv[1:] or [*SETS,'55','56','57']):
        build(k)
