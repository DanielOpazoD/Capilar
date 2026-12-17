"""Apoyo local de la distribución espacial y comparación con la mezcla previa."""
import numpy as np
from rasgos54 import BASE

def family(d,a):
    p = a['profile'].astype(float)
    t = .60+(d['span'][:,None]-.74)*np.linspace(0.,1.,46)
    cdf = p.cumsum(1)-.5*p
    med = np.array([np.interp(.5,v,b) for v,b in zip(cdf,t)])
    mid = d['times'][:,BASE]
    peak = t[np.arange(len(t)),p.argmax(1)]
    values = np.c_[d['times'],med]
    z = abs(t[:,None,:]-values[:,:,None])
    loss = z.clip(0.,3.)+.48*np.clip((z-.35)/.30,0.,1.)
    risk = (loss*p[:,None,:]).sum(2)
    score = risk[:,BASE:BASE+1]-risk
    hit = (np.clip((.6-z)/.2,0.,1.)*p[:,None,:]).sum(2)
    r = a['rem']
    debt = np.array([np.interp(v,b,u) for v,b,u in zip(values,t,r)])
    shape = np.c_[med-mid,peak-mid,(t*p).sum(1)-mid,a['visible'],hit[:,BASE],
        debt[:,BASE]-np.log(2.),np.std(r[:,-7:],1),r[:,-5:].mean(1),
        np.sqrt((((t-med[:,None])**2)*p).sum(1))]
    return values,score,hit,shape
