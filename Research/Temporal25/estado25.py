"""Inversión espacio-temporal de parches RGB observados. Sin etiquetas ni reloj simulado."""
import numpy as np
from scipy.linalg import solveh_banded
from scipy.ndimage import gaussian_filter1d


def smooth_system(H,y,t,penalty,offset):
    """Resuelve la cadena de estados con ruido de proceso proporcional a Δt.
    Energía sumada a los bloques de observación: ||D(x+offset)||² Q / Δt.
    """
    n,k = y.shape
    edges = penalty[None,:]/np.maximum(np.diff(t[:,None],axis=0),1e-4)
    band = np.zeros((k+1,n*k))
    for j in range(k):
        band[j].reshape(n,k)[:,:k-j] = np.diagonal(H,offset=-j,axis1=1,axis2=2)
    band[k,:-k] = -edges.ravel()
    band[0,:-k] += edges.ravel()
    band[0,k:] += edges.ravel()
    shift = np.diff(offset,axis=0)*edges
    rhs = y.copy()
    rhs[:-1] += shift
    rhs[1:] -= shift
    return solveh_banded(band,rhs.ravel(),lower=True,check_finite=True).reshape(n,k)


def gradient(base):
    def block(p,h,w,dy,dx):
        grad = np.gradient(p.reshape(h,w,3),dy,dx,axis=(0,1))
        return np.stack([grad[1],grad[0]],axis=-1).reshape(-1,3,2)
    return np.concatenate([block(base[:25],5,5,.24,.255),block(base[25:],4,9,.42,.19)])


def basis(rest):
    a,b = np.meshgrid(np.linspace(-1,1,5),np.linspace(-1,1,5))
    support = np.exp(-.49*(a*a+b*b)**1.4).ravel()
    # Aproximación espectral lineal local. El control de la falange tiene déficit cero.
    X = np.zeros((61,3,6))
    rgb = rest[:25]
    chroma = np.column_stack([np.full(25,.30),np.ones(25),
                    np.clip(.34+.65*rgb[:,2]/np.maximum(.04,rgb[:,1]),.4,1.15)])
    X[:25,:,0] = chroma*(.74*np.maximum(.025,rgb[:,1])**.77*support)[:,None]
    X[:,range(3),[1,2,3]] = rest
    X[:,:,4:] = gradient(rest)
    return X


def invert(obs,temporal=True,glare=True,motion=True,hold=()):
    t = obs['t']
    tail = t>=t[-1]-1.4
    frames = np.concatenate([obs['aligned'],obs['shaft']],axis=1).astype(float)/255
    linear = frames**2.2
    base = np.median(linear[tail],axis=0)
    bg = np.maximum(obs['background'].astype(float)/255,.04)**2.2
    light = gaussian_filter1d(bg/np.median(bg[tail],axis=0)-1.,1.,axis=0)
    delta = linear-base
    X = basis(base)
    # Desplazamiento medido en radios de dedo. La corrección de registro
    # se estima en el mismo sistema de ejes que los gradientes de los parches.
    ca,sa = np.cos(np.radians(obs['pose'][2])),np.sin(np.radians(obs['pose'][2]))
    pos = (obs['xy']-obs['tip'][:2])@np.array([[ca,-sa],[sa,ca]])/obs['tip'][2]
    if not motion:
        X[:,:,4:] = 0
    # Estimar el color del reflejo con testigos laterales, sin usar la duración.
    ref = delta[:,25:]-light[:,None,:]*base[25:]
    use = (ref[:,:,1]>.035)&(np.max(frames[:,25:],axis=2)<.975)
    hue = np.ones(3)
    if use.sum()>24:
        hue = np.clip(np.median(ref[use]/ref[use,1:2],axis=0),.55,1.65)
    # Reducir el peso de píxeles oscuros o recortados. El resto permanece continuo.
    valid = np.where((frames>.975)|(frames<.06),.025,1.)*[1.,1.,.64]
    valid *= np.clip((obs['quality'][:,None,None]-.92)/.065,.35,1.)
    if len(hold):
        valid[:,hold,:] = 0
    prior = np.zeros((len(t),6))
    prior[:,1:4] = light
    precision = np.array([.001,1.2,1.2,.85,.43,.43])
    penalty = np.array([.004,.036,.036,.028,.062,.062])*int(temporal)
    offset = np.zeros_like(prior)
    # Un deslizamiento positivo del parche implica una posición real menor.
    offset[:,4:] = -pos
    transformed = X.reshape(-1,6)
    robust = np.ones_like(valid)
    glint = np.zeros(delta.shape[:2])
    model = np.zeros_like(delta)
    for iteration in range(4):
        w = valid*robust
        # Complemento de Schur para un término especular por instante y parche.
        # Se permite cambiar de posición sin imponer una cinética al destello.
        color = w*hue
        den = (color*hue).sum(axis=2)
        raw = ((delta-model)*color).sum(axis=2)/np.maximum(.01,den)
        ridge = np.where(raw>0,.009,2.) if glare else np.full_like(den,1.e6)
        projected = (color.reshape(-1,3)[:,None,:] @
                     np.broadcast_to(X,(len(t),*X.shape)).reshape(-1,3,6)).reshape(len(t),-1,6)
        projected /= np.sqrt(den+ridge)[:,:,None]
        H = transformed.T @ (w.reshape(len(t),-1,1)*transformed)
        H -= projected.transpose(0,2,1)@projected
        H += np.diag(precision)
        y = (delta*w).reshape(len(t),-1) @ transformed
        y -= np.einsum('np,npk->nk',(delta*color).sum(axis=2)/np.sqrt(den+ridge),projected)
        state = smooth_system(H,y+precision*prior,t,penalty,offset)
        model = (state@transformed.T).reshape(delta.shape)
        g = np.maximum(0,((delta-model)*color).sum(axis=2)/(den+ridge))
        glint = gaussian_filter1d(g,.65,axis=0) if temporal else g
        residual = delta-model-glint[:,:,None]*hue
        robust = 1/np.sqrt(1+(residual/.021)**2)
    return dict(t=t,raw=state[:,0],exposure=state[:,1:4],position=pos-state[:,4:],
                displacement=state[:,4:],glint=glint,hue=hue,base=base,delta=delta,
                residual=residual,saturation=(frames>.975).mean(axis=(1,2)),
                confidence=obs['quality'],bg=light,observed=pos,
                condition=np.linalg.cond(H).max())
