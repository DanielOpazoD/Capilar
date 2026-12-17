"""Descriptores de continuidad, pausa, reanudación y cambio acromático por prefijo."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from estimar51 import features

def contrast(batch):
    u = batch['dense']
    a = gaussian_filter1d(u,1.55,axis=1,mode='nearest')
    span = batch['at']-batch['onset']
    t = .6+(span[:,None]-.74)*np.linspace(0.,1.,91)
    c = .5*a[:,:,0]+.3*a[:,:,1]+.2*a[:,:,8]
    scale = np.maximum(1.,np.mean(c[:,:3],1))
    y = c/scale[:,None]
    red = a[:,:,4]
    dy = -np.diff(y,axis=1)
    # Las diferencias eliminan el nivel de la cola. Medimos cambio respecto
    # a un tramo plano local incluso si aún se desconoce el color final.
    noise = .08+np.median(np.abs(u[:,:,0]-a[:,:,0]),axis=1)
    ref = np.linalg.norm(a[:,:,11:14],axis=2)
    rows = np.arange(len(y))
    f = [scale,noise,span,np.std(dy,1),np.abs(dy).sum(1),np.ptp(red,1)/scale,
         np.abs(np.diff(red,axis=1)).sum(1)/scale,np.ptp(ref,1),np.std(ref,1),
         np.std(y[:,-11:],1),np.mean(dy[:,-12:],1),np.ptp(y[:,-18:],1),
         np.std(dy[:,-21:],1),np.median(dy[:,-9:],1),np.ptp(y[:,:15],1),
         np.sum((abs(dy)<.006)&(y[:,:-1]>.06),1),np.mean(dy[:,:9],1)]
    # Cruces con persistencia. Se conservan los dos canales y la discrepancia
    # entre núcleo y periferia. La amplitud visible no se identifica con el T90.
    direct = []
    for v in (c,a[:,:,2],a[:,:,3],a[:,:,7],a[:,:,8]):
        g = v/np.maximum(.5,v[:,:4].mean(1))[:,None]
        for limit in (.65,.35,.2,.12,.075):
            below = g<=limit
            down = below[:,:-3]&below[:,1:-2]&below[:,2:-1]&below[:,3:]
            j = np.where(down.any(1),down.argmax(1),90)
            last = 90-np.argmax((~below)[:,::-1],1)
            f.extend([t[rows,j],t[rows,last],(t[rows,last]-t[rows,j]),np.sum(~below,1)])
            if limit==.12:
                direct.append(t[rows,j])
    # Buscar una caída después de un tramo estable. Requerir que no se
    # explique mejor por el rojo, los controles o un único borde del pulpejo.
    candidates = []
    for w in (5,9,13):
        k = np.arange(2*w,90-w)
        prev = c[:,k-w]
        left = c[:,k-2*w]-prev
        fall = prev-c[:,k+w]
        dc = a[:,k-w]-a[:,k+w]
        agree = np.maximum(0.,np.minimum(dc[:,:,7],dc[:,:,8]))
        resid = np.abs(dc[:,:,4])+.20*np.linalg.norm(dc[:,:,11:14],axis=2)
        instability = np.abs(left)+np.abs(c[:,k-w//2]-prev)
        merit = (np.maximum(0.,fall)+.4*agree)/(noise[:,None]*2.+.50+instability+resid)
        j = merit.argmax(1)
        index = k[j]
        z = (rows,j)
        peak = merit[z]
        dur = (t[rows,index]-t[rows,index-w*2])
        f += [peak,t[rows,index],fall[z],left[z],prev[z],resid[z],agree[z],
              instability[z],prev[z]/scale,fall[z]/scale,
              np.sum(merit>.85,1),np.mean(merit,1),np.std(merit,1),
              t[rows,index]-direct[0],dur,np.std(c[rows[:,None],index[:,None]-np.arange(w,2*w)],axis=1)]
        candidates.append([peak,t[rows,index],fall[z]/scale])
    # Calidad del cambio y secuencia, con igual dimensión a cualquier plazo.
    stats = np.stack(f,1)
    seq = np.concatenate([y[:,::3],dy[:,::3],a[:,::5,[0,2,3,4,7,8,14]].reshape(len(a),-1),
         np.std(a,1),np.ptp(a,axis=1),np.std(u-a,1),batch['q'],batch['x'][:,0,-6:]],axis=1)
    x = np.c_[stats,seq].astype('f')
    peaks = np.asarray(candidates).transpose(2,0,1)
    best = peaks[rows,peaks[:,:,0].argmax(1)]
    extra = np.c_[best,scale,noise,np.ptp(red,1)/scale,np.median(direct,0),np.ptp(direct,axis=0)]
    assert np.isfinite(x).all()
    return x,extra

def describe(batch):
    a,b = contrast(batch)
    x,_ = features(batch,0)
    return a,np.c_[a,x],b
