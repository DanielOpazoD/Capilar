"""Contrastes de color y control de reposo por vías independientes."""
import numpy as np
from representacion40 import CORE,OUTER

N = 76
TIMES = np.arange(2,N+2)/10.
GROUPS = [CORE,OUTER,tuple(range(25)),tuple(range(25,50)),
          tuple(range(5)),tuple(range(20,25)),tuple(range(0,25,5)),tuple(range(4,25,5))]


def components(rgb):
    z = np.log(np.clip(rgb,.022,.99))
    return np.concatenate((z[:,:,:1],z[:,:,1:]-z[:,:,:1]),2)


def robust_ref(value,base,valid):
    # Cada parche conserva su identidad. No elegir una zona nueva porque al final
    # coincida con el color esperado. Limitar la contribución de reflejos locales.
    diff = value-base
    score = ((diff/np.array([.14,.040,.055],'f'))**2).sum(2)
    w = valid[None,:]/(1.+score)
    avg = (diff*w[:,:,None]).sum(1)/w.sum(1)[:,None].clip(.1)
    bound = np.array([.12,.04,.04],'f')
    return avg.clip(-bound,bound)


def reference(z,ref):
    # Mediana espacial al fijar la vista, con exclusión de fondos y saturación.
    a = ref[50:86]
    mid = np.median(a,0)
    dist = abs(a-mid)
    ok = np.all(dist<=np.maximum([.32,.075,.10],3.5*np.median(dist,0)),1)&(a[:,0]<-.07)
    if ok.sum()<5:
        return None
    near,far = (robust_ref(z[:,50+i:68+i],a[i:i+18],ok[i:i+18]) for i in (0,18))
    stable = robust_ref(z[:,50:86],a,ok)
    return mid,stable,near,far


def summary(z):
    return [np.median(z[:,ids],axis=1) for ids in GROUPS]


def post(rgb,t,good):
    # Todos los elementos de esta función son posteriores a la retirada.
    z = components(rgb)
    use = good&(t>=.49)&(t<=1.08)
    if use.sum()<3:
        return None
    ref = np.median(z[use],axis=0)
    a = reference(z,ref)
    if a is None:
        return None
    base,delta,near,far = a
    values = summary(z)
    center,edge,all25,second = values[:4]
    anchor = base+delta
    dispersion = np.std(z[:,:25],1)
    slope = np.quantile(z[:,:25],[.20,.80],axis=1).transpose(1,0,2)
    # Contrastes internos independientes de la falange y de la ganancia global.
    f = np.column_stack([center-anchor,all25-anchor,second-anchor,center-edge,
                         center-second,values[4]-values[5],values[6]-values[7],
                         dispersion,slope[:,0]-anchor,slope[:,1]-anchor,near-far,delta,
                         np.repeat(base[None],len(t),axis=0)])
    return np.column_stack([f,f[:,:30]-np.median(f[use,:30],0)]).astype('f')


def veto_features(rgb,rest):
    # Solo para comprobar si el color actual concuerda con el reposo.
    # No se usa esta representación para estimar el instante del cruce.
    z = components(rgb)
    p = components(rest[None])[0]
    ref = reference(z,p)
    if ref is None:
        return None
    base,delta,near,far = ref
    d = (z-p)-delta[:,None,:]
    c = summary(d)
    core,edge,all25,tip = c[:4]
    v = d[:,:25]
    # Contrastar cambios G/R y B/R, que no varían igual al moverse un reflejo.
    diff = v[:,:,1]-.55*v[:,:,2]
    q = np.quantile(v,[.15,.35,.65,.85],axis=1).transpose(1,0,2).reshape(len(z),-1)
    info = np.column_stack([core,edge,all25,tip,core-edge,core-tip,*c[4:],v.std(1),q,
                            np.quantile(diff,[.1,.25,.5,.75,.9],1).T,near-far,delta,
                            np.repeat(base[None],len(z),axis=0),
                            np.repeat(np.median(p[:25],axis=0)[None],len(z),axis=0)])
    return info.astype('f')


def packet(z):
    if not z:
        return None
    t = z['at']-z['m']['onset']
    good = (z['support']>=.40)&(z['spread']<1.25)&np.isfinite(z['rgb']).all(axis=(1,2))
    ix = np.floor((t+1.e-7)*10).astype(int)-2
    take = (ix>=0)&(ix<N)
    f = post(z['rgb'][take],t[take],good[take])
    if f is None:
        return None
    ids = ix[take]
    mask = np.zeros(N,dtype='f')
    mask[ids] = good[take]
    if mask.sum()<10:
        return None
    features = np.zeros((N,f.shape[-1]),'f')
    at = np.full(N,100.,'d')
    features[ids],at[ids] = f,z['at'][take]
    a = dict(m=z['m'],mask=mask,f=features,at=at,visible=good,absolute=z['at'])
    if 'rest' in z and float(z['rest_support'])>=.32:
        v = veto_features(z['rgb'],z['rest'])
        if v is not None:
            a['veto'] = v
    return a
