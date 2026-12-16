"""Componente espacial dominante sin sumar pequeños incrementos entre cuadros."""
import numpy as np
from optica45 import END,REGIONS,channels,photo,upto


def map_views(z):
    if not z:
        return None
    t = z['at']-z['m']['onset']
    ok = (z['support']>=.40)&(z['spread']<1.25)&np.isfinite(z['rgb']).all(axis=(1,2))
    use = ok&(t>=.49)&(t<=1.5)
    if use.sum()<5:
        return None
    v = channels(z['rgb'][:,:68])[:,:,1:3]
    delta = v-np.median(v[use],0)
    # La mediana de los cambios de toda la malla absorbe la componente común.
    delta -= np.median(delta,1,keepdims=True)
    w = ((t<=END[:,None]+1.e-7)&(t>END[:,None]-.8+1.e-7)&ok).astype('f')
    w /= w.sum(1,keepdims=True).clip(1.)
    return w@delta.clip(-.19,.19).reshape(len(t),-1)


def dominant(views,idx,times):
    v = views[idx]
    # Cinco pasos de potencia. La orientación se fija en el contraste del pulpejo
    # respecto a la primera vista y no con el tipo del video.
    x = v-v.mean(0)
    a = v[:3].mean(0)-v[-4:].mean(0)
    eps = 1.e-7
    for _ in range(5):
        a = (x@a)@x
        a = a/max(eps,float(np.linalg.norm(a)))
    y = x@a
    rho = float((y@y)/max(eps,float((x*x).sum())))
    if a[:50:2].mean()<0.:
        a,y = -a,-y
    shape = a.reshape(-1,2)
    chroma = shape[:,0]-.55*shape[:,1]
    c,e = [float(chroma[k].mean()) for k in REGIONS[:2]]
    span = float(np.median(y[:3])-np.median(y[-4:]))
    scale = max(.06,span)
    curve = ((y-np.median(y[-4:]))/scale).clip(-2.,3.)
    energy = float(np.mean(chroma[:25]>0.))
    return dict(rho=rho,align=c-e,amp=span,weight=energy,core=c,edge=e,
          slope=float(np.median(abs(np.diff(curve[-9:])))),
          change=float(np.median(curve[(times>=times[-1]-4.)&(times<=times[-1]-1.5)]))
                    if ((times>=times[-1]-4.)&(times<=times[-1]-1.5)).any() else 0.,
          y=curve)


def augment(z,profiles,p=None):
    if not profiles:
        return
    image = map_views(z)
    p = p or photo(z)
    for k,row in profiles.items():
        a = row['info']
        i = upto(p,int(k))
        val = dominant(image,i,a[:,0])
        row['info'] = np.column_stack([a,val.pop('y')]).astype('f')
        row['rank'] = val
