"""Estimador físico auxiliar propuesto por Gemini Neon. La asíntota se estima en cada prefijo."""
import numpy as np
from scipy.ndimage import median_filter
from observar38 import AXIS
from representacion40 import CORE

EXP = np.linspace(.65,1.95,21)
U = AXIS.astype('d')[None,:]**EXP[:,None]


def coupling(y,s):
    v = np.diff(s)
    z = np.diff(y)
    m = np.ones(len(v))
    for _ in range(3):
        gamma = float(np.clip((m*v)@z/((m*v)@v+1.e-5),0.,.8))
        d = abs(z-gamma*v)
        m = np.minimum(1.,max(.002,1.6*np.median(d))/np.maximum(d,1.e-6))
    return gamma


def integral(g):
    valid = (g[:,-1]>.5)&(AXIS>=.65-1.e-6)
    if valid.sum()<10:
        return None
    rgb = np.log(g[valid,:204].reshape(-1,68,3).astype('d').clip(.025,.99))
    chroma = rgb[:,:,1]-rgb[:,:,0]
    c = np.median(chroma[:,CORE],1)
    shaft = np.median(chroma[:,50:68],1)
    gamma = coupling(c,shaft)
    y = median_filter(c-gamma*(shaft-np.median(shaft[:5])).clip(-.06,.06),size=3,mode='nearest')
    # Perfilar la forma. Integrar la ecuación de relajación en u=t^p.
    u = U[:,valid]
    weights = np.clip((AXIS[valid].astype(float)-.5)/.8,.20,1.)
    weights /= weights.sum()
    step = np.diff(u,axis=1)*(.5*(y[1:]+y[:-1]))
    a = np.column_stack((np.zeros(len(EXP)),np.cumsum(step,axis=1)))
    v = u-(u@weights)[:,None]
    q = a-(a@weights)[:,None]
    q -= v*((q*v)@weights/((v*v)@weights).clip(1.e-8))[:,None]
    yy = y-y@weights
    k = -(q@(weights*yy))/((q*q)@weights).clip(1.e-10)
    t = (np.log(10.)/k.clip(1.e-6))**(1./EXP)
    phi = np.exp(-k.clip(1.e-6)[:,None]*u)
    w = phi-(phi@weights)[:,None]
    amp = (w@(weights*yy))/((w*w)@weights).clip(1.e-9)
    limit = y@weights-amp*(phi@weights)
    sq = ((yy-w*amp[:,None])**2)@weights
    ok = (k>0.)&(t>=.4)&(t<36.)&(amp>.025)&(amp<.7)
    if not ok.any():
        return None
    floor = sq[ok].min()
    scale = max(.0025**2,floor)*3./len(y)
    prob = np.exp(-.5*(sq-floor).clip(0.)/scale)*ok
    prob /= prob.sum()
    def spread(z):
        return float(np.sqrt(prob@((z-prob@z)**2)))
    amplitude = float(prob@amp)
    drop = float(np.median(y[:5])-np.median(y[-5:]))
    return dict(t=float(prob@t),sd=spread(t),amp=amplitude,limit=float(prob@limit),
                sig=spread(limit),rem=float(prob@(amp*phi[:,-1])),
                resid=float(np.sqrt(prob@sq)/amplitude),gamma=gamma,drop=drop,
                raw=float(np.median(c[:5])-np.median(c[-5:])),
                shaft=float(np.median(shaft[-5:])-np.median(shaft[:5])))
