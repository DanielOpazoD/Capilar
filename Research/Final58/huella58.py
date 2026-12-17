"""Separar la evolución espacial de la comparación final con el reposo."""
import numpy as np
from campo58 import INNER,XY,edges
from scipy.ndimage import gaussian_filter1d

POS = np.c_[np.ones(25),XY].astype('f')
PROJ = (np.eye(25)-POS@np.linalg.pinv(POS)).astype('f')
RADIAL = (XY*XY).sum(1)
RADIAL -= RADIAL.mean()

def optics(a):
    q = 100.*np.log((a.astype('f')/65535.).clip(.025,.98))
    near,far = np.median(q[:,:,50:68],2),np.median(q[:,:,68:86],2)
    h = gaussian_filter1d(q[:,:,:25]-.5*(near+far)[:,:,None],.95,axis=1,mode='nearest')
    c = h[:,:,:,2]+.45*h[:,:,:,1]-1.45*h[:,:,:,0]
    return c,h[:,:,:,0],h[:,:,:,1]-h[:,:,:,0],near-far

def mean_z(x,w):
    return (x*w).sum(2)/w.sum(2).clip(.01)

def projection(x,y,w,ridge=.5):
    return mean_z(x*y,w)/(ridge+mean_z(y*y,w))

def deplane(c,red,w):
    x,y = c@PROJ,red@PROJ
    beta = projection(x,y,w,1.)
    return x-beta[:,:,None]*y

def match(a):
    # Se mantiene el origen absoluto para que el residuo no desaparezca por construcción.
    c,r,g,_ = optics(a)
    w = (1./(1.+(np.ptp(r[:,-8:],1,keepdims=True)/5.)**2))
    q = deplane(c,r,w)
    m0 = q[:,:4].mean(1,keepdims=True)
    h = projection(q,m0,w)
    j = mean_z(q*RADIAL,w)
    center = q[:,:,INNER].mean(2)-q[:,:,~INNER].mean(2)
    high = np.sqrt(mean_z(q*q,w))
    rate = np.mean(np.diff(h,axis=1)[:,-7:],1)
    drift = np.diff(c,axis=1)
    dr = np.diff(r,axis=1)
    co = projection(drift,dr,w)
    def summaries(y):
        return np.c_[y[:,:4].mean(1),y[:,-7:].mean(1),y[:,-7:].std(1),np.ptp(y,1)]
    return np.c_[summaries(h),summaries(j),summaries(center),summaries(high),
             summaries(co),rate,w.mean((1,2)),w.min((1,2))].astype('f')

def veto(a,r,u):
    # Solo este canal recibe la imagen anterior. Las comprobaciones de nivel usan
    # el mismo registro del pulpejo y el cambio cromático de la falange.
    ok = np.any(r>0,axis=(1,2))&(u[:,2]>=.38)
    q = 100.*np.log((a.astype('f')/65535.).clip(.025,.98)/r[:,None].clip(.025,.98))
    first,last = np.median(q[:,:3],1),np.median(q[:,-6:],1)
    near = np.median(q[:,:,50:68],2)
    far = np.median(q[:,:,68:86],2)
    h = q[:,:,:25]-.5*(near+far)[:,:,None]
    color = h[:,:,:,2]+.45*h[:,:,:,1]-1.45*h[:,:,:,0]
    red = h[:,:,:,0]
    early,late = np.median(color[:,:3],1),np.median(color[:,-6:],1)
    wr = 1./(1.+(np.ptp(red[:,-7:],1)/4.)**2+(np.median(red[:,-6:],1)/10.)**2)
    energy = (wr*early**2).sum(1)
    scalar = (wr*late*early).sum(1)/(10.+energy)
    ea,eb = edges(early[:,None])[:,0],edges(late[:,None])[:,0]
    edge = (ea*eb).sum(1)/(15.+(ea*ea).sum(1))
    def delta(x):
        return x[:,:,2]+.45*x[:,:,1]-1.45*x[:,:,0]
    def feat(p):
        return np.c_[np.median(p,1),p.mean(1),p.std(1),np.median(p[:,INNER],1),np.median(p[:,~INNER],1)]
    gap = (last[:,:25]-np.median(last[:,50:],1,keepdims=True))
    stability = np.std(color[:,-7:],1)
    residue = late-scalar[:,None]*early
    static = late@PROJ
    template = early@PROJ
    shape = (static*template).sum(1)/(10.+(template*template).sum(1))
    v = np.c_[ok,u[:,2],scalar,edge,shape,energy/25.,wr.mean(1),feat(early),feat(late),feat(residue),
          feat(stability),feat(gap[:,:,0]),feat(gap[:,:,1]-gap[:,:,0]),feat(gap[:,:,2]-gap[:,:,0]),
          feat(delta(last[:,:25])),feat(delta(first[:,:25])),np.median(last[:,50:],1),
          np.median(last[:,50:68],1)-np.median(last[:,68:86],1)]
    v[~ok] = 0.
    return v.astype('f')
