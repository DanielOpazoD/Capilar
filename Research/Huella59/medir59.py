"""Reconstrucción retrospectiva a la fecha de la visita. Dos mallas, referencia falángica aparte."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from pulpejo59 import signals
from huella58 import PROJ,INNER,veto
from campo58 import XY
from red59 import predict
from banco59 import ROOT,pool_init,save

def light(a):
    q = 100.*np.log((a.astype('f')/65535.).clip(.025,.98))
    c = q[...,2]+.45*q[...,1]-1.45*q[...,0]
    r = q[...,0]
    dx,dy = (np.diff(t[:,:,50:],axis=1) for t in (r,c))
    w = 1.
    for _ in range(4):
        beta = (w*dx*dy).sum((1,2))/(120.+(w*dx*dx).sum((1,2)))
        beta = beta.clip(-2.,2.)[:,None,None]
        w = 1./np.maximum(1.,np.abs(dy-beta*dx)/1.5)
    def clean(c,r):
        y = c-beta*r
        ref = .5*(np.median(y[:,:,50:68],2)+np.median(y[:,:,68:],2))
        return y[:,:,:50]-ref[:,:,None]
    return clean(c,r),beta,clean

def mode(a):
    # Modo dominante robusto. Restar la media para identificar la dirección
    # pero no al proyectar la señal inicial y la tardía.
    q,beta,clean = light(a)
    v = gaussian_filter1d(q,1.,axis=1,mode='nearest')
    y = v[:,:,:25]@PROJ
    u = y-y.mean(1,keepdims=True)
    s = u[:,:6].mean(1)-u[:,-6:].mean(1)
    w = np.ones_like(y)
    for _ in range(5):
        s /= np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1.e-5)
        h = ((s[:,None]*u*w).sum(2)/(.001+(s[:,None]**2*w).sum(2)))[:,:,None]
        error = np.abs(u-h*s[:,None])
        w = np.minimum(1.,1.5/np.maximum(.01,error))
        s = (u*h*w).sum(1)/(.001+(h*h*w).sum(1))
    s /= np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1.e-5)
    return v,(y*s[:,None]).sum(2),beta,clean

def project(y,f):
    return (y*f[:,None]).sum(2)/np.maximum(.0001,(f*f).sum(1)[:,None])

def anchored(r,u,origin,y,clean):
    pre = 100.*np.log(r[:,None].clip(.025,.98))
    ref = clean(pre[...,2]+.45*pre[...,1]-1.45*pre[...,0],pre[...,0])
    valid = (u[:,2]>=.38)&np.any(r>0,axis=(1,2))
    # El valor de reposo únicamente sirve para descartar una medición.
    output = []
    for q in np.split(y-ref,2,2):
        p = project(q,origin)
        a,b = np.median(p[:,:3],1),np.median(p[:,-6:],1)
        left = q[:,-6:].mean(1)-b[:,None]*origin
        output.extend([a,b,b/np.maximum(2.,a),np.std(p[:,-6:],1),
                       np.std(left,1),np.median(abs(left),1)])
    out = np.stack(output,1)
    out[~valid] = 0.
    return out

def measure(a,b,r,u,fold=None,features=None,show=False):
    x,c = features if features is not None else signals(a,b)
    f,d,prog,dist,q = predict(x,c,fold)
    y,h,beta,clean = mode(a)
    pre = np.c_[veto(a,r,u)[:,:7],anchored(r,u,f,y,clean)]
    rem = project(d,f)
    inner = project(d[:,:,INNER],f[:,INNER])
    outer = project(d[:,:,~INNER],f[:,~INNER])
    deform = np.sqrt(np.mean((d-rem[:,:,None]*f[:,None])**2,2))
    obs = project(x[:,:,:,5],f)
    p0,p1 = [project(v,f) for v in np.split(y,2,2)]
    t = b[:,:,0]
    avg = (dist*t).sum(1)
    sd = np.sqrt((dist*(t-avg[:,None])**2).sum(1))
    def summarize(z):
        return np.c_[z[:,:3].mean(1),z[:,-6:].mean(1),z[:,-6:].std(1),z.mean(1),np.ptp(z,1)]
    center = f@XY/f.sum(1,keepdims=True).clip(.001)
    post = np.c_[avg,sd,q,f.mean(1),f.max(1),f.std(1),center,beta[:,0,0],
                 *[summarize(z) for z in [rem,prog,inner,outer,deform,obs,h,p0,p1,p0-p1]]]
    trail = np.stack([t,rem,prog,inner,outer,deform,dist,h,obs,p0,p1],2)
    if not all(np.isfinite(p).all() for p in (pre,post,trail)):
        raise ValueError('Huella sin datos finitos')
    out = []
    for j in range(len(t)):
        z = dict(at=float(u[j,1]),onset=float(u[j,0]),post=post[j].tolist(),pre=pre[j].tolist(),
                 trail=trail[j].tolist(),origin=f[j].tolist())
        if show:
            z.update(maps=d[j].tolist(),raw=x[j,:3,:,5].mean(0).clip(0.).tolist())
        out.append(z)
    return out

def historical(k):
    from historico59 import observations
    a = observations(k)
    fold = k if k!='58' else None
    p = dict(np.load(ROOT/f'diseno-{k}.npz')) if fold else None
    out = []
    for j in range(0,len(a['a']),96):
        sl = slice(j,j+96)
        feats = (p['x'][sl],p['c'][sl]) if p else None
        items = measure(*(a[v][sl] for v in 'abru'),fold=fold,features=feats)
        # Conservar la precisión sin serializar toda la trayectoria a texto.
        out.extend(items)
    tr = np.array([w.pop('trail') for w in out],'f')
    np.savez(ROOT/f'trazas-{k}.npz',tr=tr,keys=a['keys'])
    save(ROOT/f'campo-{k}.json',out)
    print(k,len(out),flush=True)

if __name__=='__main__':
    pool_init()
    for k in ('55','56','57','58'):
        historical(k)
