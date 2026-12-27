"""Lectura relativa en el sistema del dedo. Ninguna entrada del generador."""
import numpy as np
from huella47 import grid

# 5 × 5 de contacto, 5 × 5 de punta y referencias sobre la falange.
U,V = np.meshgrid(np.linspace(-1.,1.,5),np.linspace(-1.,1.,5))
U,V = U.ravel(),V.ravel()
HALVES = [U<0,U>0,V<0,V>0]
RINGS = [U**2+V**2<=.6,U**2+V**2>=1.]
EPS = 1.e-6

def channels(rgb):
    a = np.log(np.clip(rgb,.025,.985))*100.
    r,g,b = np.moveaxis(a,-1,0)
    return np.stack([1.45*r-.45*g-b,r,r-g,r-b],axis=-1)

def time_features(t,v):
    # hileras de tiempo y columnas de señal. Estimar fechas con interpolación
    # y conservar el residuo sin hacer monótonas las pausas ni el rebote.
    a = v[-2:].mean(0)-v[0]
    normalized = (v-v[0])/np.maximum(2.,a)
    smooth = (normalized+np.vstack([normalized[0],normalized[:-1]])+
              np.vstack([normalized[1:],normalized[-1]]))/3.
    k = np.arange(v.shape[1])
    crosses = []
    for q in (.25,.5,.75,.9):
        reached = smooth>=q
        j = np.where(reached.any(0),reached.argmax(0),len(t)-1).clip(1)
        lower = smooth[j-1,k]
        f = np.clip((q-lower)/np.maximum(.01,smooth[j,k]-lower),0.,1.)
        crosses.append(t[j-1]+f*(t[j]-t[j-1]))
    velocity = np.diff(smooth,axis=0)/np.diff(t)[:,None]
    accel = np.diff(velocity,axis=0)
    pause = np.minimum.accumulate(velocity,axis=0)
    late_gain = (velocity-pause).max(0)
    desc = np.stack([*crosses,crosses[3]-crosses[1],a,velocity.max(0),velocity.min(0),
          velocity[-2:].mean(0),accel.max(0),accel.min(0),late_gain,
          np.abs(np.diff(smooth,axis=0)).sum(0),smooth[-4:].std(0),
          t[1:][velocity.argmax(0)],1.-smooth.mean(0)],axis=1)
    return desc,smooth

def field(z,end):
    if not z or z['m']['at']>end+EPS:
        return
    m = z['m']
    age = min(10.,end-m['onset'])
    t = z['at']-m['onset']
    keep = (t>=.46)&(t<=age+EPS)&(z['support']>=.4)&(z['spread']<1.25)
    keep &= np.isfinite(z['rgb']).all((1,2))
    ids = np.flatnonzero(keep)
    if len(ids)<26 or t[ids[0]]>.85 or age-t[ids[-1]]>.37:
        return
    labels = np.floor((t[ids]-.45)/.5).astype(int)
    groups = [ids[labels==k] for k in np.unique(labels) if np.sum(labels==k)>=3]
    if len(groups)<6:
        return
    times = np.array([np.mean(t[g]) for g in groups])
    if times[0]>1. or np.diff(times).max()>1.24 or age-times[-1]>.72:
        return
    data = channels(z['rgb'][ids,:86].astype(float))
    bins = [np.searchsorted(ids,g) for g in groups]
    base = np.array([np.median(data[g],axis=0) for g in bins])
    velocity_noise = np.median(abs(np.diff(data,axis=0)),axis=0)
    rel = base-base[0]
    # Cada trayectoria usa los mismos puntos, también cuando el centro del brillo se mueve.
    c = rel[:,:25]
    tip = rel[:,25:50]
    near = np.median(rel[:,50:68],axis=1)
    far = np.median(rel[:,68:86],axis=1)
    ref = (near+far)/2.
    core = np.median(c,axis=1)
    top = np.median(tip,axis=1)
    d = c-ref[:,None]
    # Proyección local del brillo común. Separar señal cromática y cambio del rojo.
    x = d[:,:,0]
    light = d[:,:,1]
    x = x-x[:1]
    colors = np.column_stack([core[:,0],top[:,0],core[:,0]-near[:,0],core[:,0]-far[:,0],
                 top[:,0]-ref[:,0],2.*(core[:,2]-ref[:,2]),core[:,3]-ref[:,3]])
    desc,norm = time_features(times,colors)
    halves = np.stack([np.median(x[:,q],axis=1) for q in HALVES+RINGS],axis=1)
    parts,local = time_features(times,halves)
    amp = np.median(colors[-2:,:5])
    # La amplitud describe soporte local, no un porcentaje de sangre.
    whole = x[-2:].mean(0)
    weight = np.clip(whole,0,30)/(velocity_noise[:25,0]+.6)
    w = weight/np.maximum(weight.sum(),.01)
    high = np.ptp(light,axis=0)
    trans = z['delta'][ids]
    overall = np.r_[age, times[0],times[-1],np.diff(times).max(),len(times),
         m['radius'],m['confidence'],m['mass'],m['distance'],m['after'],
         np.median(z['support'][ids]),np.median(z['spread'][ids]),np.ptp(trans,axis=0),
         np.mean(z['rgb'][ids,:50]>.97),amp,np.median(velocity_noise[:25],axis=0)]
    # Remuestreo a posiciones de edad fijas, solo entre datos ya vistos.
    at = np.arange(1.,10.,.5)
    def sample(v):
        return np.asarray([np.interp(at,times,a) for a in v.T])
    chrono = np.r_[overall,np.median(desc,axis=0),np.ptp(desc[:5],axis=0),
            desc[:5,:5].T.ravel(),sample(np.column_stack([np.median(norm[:,:5],axis=1),
            colors[:,2],colors[:,3],core[:,1]-ref[:,1],near[:,0]-far[:,0]])).ravel()]
    peak = np.abs(light).max(1)
    grad = np.diff(x,axis=0)
    energy = np.abs(grad)
    centers = energy@np.stack([U,V],1)/np.maximum(.01,energy.sum(1,keepdims=True))
    coherent = np.abs(grad.mean(1))/np.maximum(.05,energy.mean(1))
    difference = np.column_stack([local[:,0]-local[:,1],local[:,2]-local[:,3],local[:,4]-local[:,5]])
    slope = np.diff(local,axis=0)
    outside = np.abs(c[:,:,:1]-tip[:,:,:1])
    local_desc = np.r_[parts[:,3],np.median(parts,axis=0),np.ptp(parts,axis=0),
            np.ptp(whole),np.std(whole),w@U,w@V,(w>.015).sum(),
            np.median(high),high.max(),np.median(peak),np.std(peak),np.max(peak),
            np.mean(centers,axis=0),np.std(centers,axis=0),np.abs(centers).max(),
            np.median(coherent),coherent.min(),coherent.max(),np.std(slope,axis=1).max(),
            np.std(difference,axis=0),np.ptp(difference,axis=0),np.mean(outside),np.max(outside),
            np.mean(difference,axis=0),np.median(np.abs(difference),axis=0),
            sample(np.column_stack([difference,np.std(x,axis=1),np.std(light,axis=1)])).ravel()]
    # Control independiente del reposo. Solo entra en la autorización.
    rest = None
    if 'rest' in z and float(z['rest_support'])>=.38:
        pre = channels(z['rest'][:86].astype(float))
        last = np.median(base[-3:],axis=0)
        initial = base[0]
        def delta(a):
            u = a-pre
            return np.stack([np.median(u[lo:hi],axis=0) for lo,hi in ((0,25),(25,50),(50,68),(68,86))])
        def view(a):
            b = delta(a)
            return np.stack([b[0],b[1],b[0]-b[2],b[0]-b[3],b[1]-b[2],b[1]-b[3]])
        early,late = -view(initial),-view(last)
        ratio = late/np.maximum(early,2.)
        scores = (early[:,[0,2,3]]*late[:,[0,2,3]]).sum(1)/np.maximum(4.,(early[:,[0,2,3]]**2).sum(1))
        rest = np.r_[z['rest_support'],early.ravel(),late.ravel(),ratio.ravel(),scores,
                    np.median(scores[2:]),np.std(scores[2:]),np.median(late[2:,0])]
    if not np.isfinite(np.r_[chrono,local_desc]).all() or (rest is not None and not np.isfinite(rest).all()):
        return
    return dict(t=times,chrono=chrono,spatial=local_desc,guard=rest,x=x,light=light,parts=parts,
           amp=float(amp),clocks=desc[:5,3],phase=difference,rows=groups,coherence=coherent,
           centroid=centers,weight=w,channels=colors)

def vector(v):
    return dict(base=v['chrono'],spatial=v['spatial'],
           guard=v['guard'] if v['guard'] is not None else np.zeros(82),
           has=v['guard'] is not None,clocks=v['clocks'],amp=v['amp'])
