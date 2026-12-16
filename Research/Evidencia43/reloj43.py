"""Aprender solo el residuo de los relojes. Ningún dato de reposo, de duración o de identidad."""
import numpy as np
from politica41 import clock


def predictors(x,beta):
    s,n,c,p,v = (x[k] for k in ('signal','net','color','light','other'))
    f = x.get('phys')
    t = clock(x,beta)
    # Diferencias entre cronómetros, déficit óptico en torno al cruce candidato y forma.
    def around(k):
        return (s[k]-.1)/.06 if s[k] is not None else 0.
    def offset(k,rate):
        return (s[k]-rate*t)/2. if s[k] else 0.
    w = min(1.,.60/max(.10,f['sd']),.045/max(.01,f['resid'])) if f else 0.
    features = [1.,(t-10.)/5.,max(0.,t-13.)/4.,c['t']-t,n['tt']-t,v['direct']-t,
                v['f56']-t,v['phase_history']-t,c['relative']-t,(c['debt']-.04)/.03,
                (n['debt']-.04)/.03,(c['gap']/p['exc']-.04)/.05,(p['exc']-.12)/.06,
                p['rate']/.035,p['change']/.06,n['width']-1.,(c['rel_sd']-1.)/.5,
                offset('t90',1.),offset('t80',.70),offset('t50',.35),around('center'),
                around('left'),around('right'),(s['d']-.04)/.04,s['drop']/.06,
                (s['early']-.7)/.2,(s['uncertainty']-.5)/.2,
                w*np.clip((f['t']-t)/3.,-3.,3.) if f else 0.,w,(f['shaft']/.04 if f else 0.)]
    return t,np.clip(features,-2.,2.)


def fit(z,y,weights,penalty):
    # IRLS con pérdida de Huber. Un video largo no aporta más masa que uno corto.
    w = weights
    for _ in range(12):
        coef = np.linalg.solve(z.T@(w[:,None]*z)+penalty*np.eye(z.shape[1]),z.T@(w*y))
        w = weights*np.minimum(1.,.60/np.maximum(.001,abs(y-z@coef)))
    return coef
