"""Reloj sin reposo, doble contraste de reposo solo para el veto de cifras nuevas."""
import numpy as np
from seguir51 import CORE,EPS,motion,locate,track,checkpoint
from optica49 import support
from rasgos50 import describe

def temporal(rgb):
    a = np.log(rgb.clip(.025,.98))*100.
    # Se sigue cada parche desde su propia referencia final. Peso constante por
    # trayectoria, conservando la identidad aunque el foco se desplace.
    a = a-np.median(a[-4:],axis=0)
    near,far = np.median(a[:,49:117],1),np.median(a[:,-68:],1)
    z = a[:,:49]-.5*(near+far)[:,None]
    r,g,b = z.transpose(2,0,1)
    c = .45*g+b-1.45*r
    skin = np.all((rgb[:,:49]>.025)&(rgb[:,:49]<.97),axis=2)
    good = skin.mean(0)>=.96
    scale = np.ptp(r,axis=0)
    weights = good/(1.+(scale/8.)**2)
    w = weights/max(.01,weights.sum())
    clean = c@w
    med = np.median(c,1)
    delta = c-clean[:,None]
    spatial = (delta*w)@np.c_[CORE,(CORE**2).sum(1)]
    series = np.c_[med,clean,np.median(r,1),np.std(r,1),np.std(c,1),
               (g-r)@w,(b-r)@w,spatial,near-far]
    return series.astype('f'),float(good.mean())

def veto(rgb,rest,core,pre):
    # Comparar el color inicial tanto en el sitio de 50 como en el centro a prueba.
    # Mismo número de parches en todos los resúmenes del veto.
    inside = np.argsort(np.linalg.norm(CORE,axis=1),kind='stable')[:25]
    ix = np.r_[inside,np.arange(0,49,2),49+np.round(np.linspace(0,152,36)).astype(int)]
    data = np.stack([rgb,core[:,ix]])
    p = np.stack([rest,pre[ix]])[None].repeat(3,axis=0)
    p[:,:,0:50,0] += np.array([0.,1.,-1.])[:,None,None]/255.
    p[:,:,0:50,2] -= np.array([0.,1.,-1.])[:,None,None]/255.
    sample = np.tile(data,(3,1,1,1))
    return support(sample,p.clip(0.,1.).reshape(6,86,3)).reshape(3,-1)

def observe(path,z,end):
    v = motion(path,z,end)
    if not v:
        return None,'registro'
    loc = locate(v)
    if not loc:
        return None,'huella'
    if loc['spread']>.24 or np.linalg.norm(loc['shift'])>.82*v['r']:
        return None,'huella inestable'
    ids = v['ids']
    views = []
    for center in (loc['shift'],np.zeros(2)):
        data = track(v,center)
        if data is None:
            return None,'borde'
        rgb,pre,ix = data
        u,good = temporal(rgb)
        aux = [good,float((v['mat'][:,4]>0.).mean()),np.median(z['support'][ids]),
                 np.median(z['spread'][ids]),float(v['end']),z['m']['confidence']]
        if good<.72 or not np.isfinite(u).all():
            return None,'saturación'
        g = None
        if pre is not None and np.isfinite(z['rest']).all():
            prev = np.median(z['rgb'][ids[ix],:86],axis=1)
            if np.isfinite(prev).all():
                g = veto(prev,z['rest'][:86],rgb,pre)
        views.append((u,aux,g))
    series,quality,checks = zip(*views)
    has = all(q is not None for q in checks)
    x = np.c_[describe(np.stack(series)),np.asarray(quality,dtype='f')]
    return dict(x=x,g=np.stack(checks) if has else np.zeros((2,3,564),dtype='f'),
        has=has,series=np.stack(series),at=float(end),shift=loc['shift'],votes=loc['votes'],
        spread=loc['spread'],base=v['base'],r=v['r'],mat=v['mat'],stamps=z['at'][ids],
        delta=z['delta'][ids],turn=v['turn'],age=v['age'],onset=z['m']['onset']), 'mapa'

def deadline(z,e):
    end = checkpoint(z)
    if e and (end is None or e['at']<=end+EPS):
        return e['at']
    return end

def context(e):
    span = e['at']-e['onset']
    return np.asarray([span,e['t90'],e['interval'],e['t90']/max(.1,span),span-e['t90'],
          e['radius'],e['branch']=='rápido',e['branch']=='color y fase 40C'],dtype='f')
