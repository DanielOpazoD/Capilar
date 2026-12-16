"""Hipótesis independiente tras el examen 39. Admisión óptica más reloj a dos escalas."""
from math import isfinite
import numpy as np
from evidencia39 import same
from calibrarB39 import adjusted


def clocks(q):
    return [q[k] for k in ('compact','f56','phase_history','fraction','direct','adjusted')]


def elapsed(q):
    return q['end']-float(np.median(clocks(q)))


def estimate(q,mode='escalas'):
    # El momento del cierre y el reposo inicial quedan fuera de los estimadores de tiempo.
    if np.median(clocks(q))<9.:
        return .75*q['native']+.25*q['phase_history']
    if mode=='robusto':
        return adjusted(q)
    mid = .30*q['compact']+.35*q['phase_history']+.15*q['f56']+.20*q['direct']
    if mode=='base':
        return mid
    weight = min(1.,max(0.,(mid-8.)/2.))
    early = min(1.,max(0.,(7.-elapsed(q))/3.))
    if mode=='escalas':
        return mid+.35*early
    if mode!='mixto':
        raise ValueError(mode)
    # Mezcla acotada para no propagar predicciones extremas a la primera cifra.
    bias = np.clip(adjusted(q)-mid,-1.2,1.2)
    native = .75*q['native']+.25*q['phase_history']
    return float((1.-weight)*native+weight*(mid+.35*early+.30*bias))


def allow(q,confirmed):
    if not all(isfinite(q[k]) for k in q):
        return False
    if np.median(clocks(q))<9.:
        return (confirmed and .5<elapsed(q)<10. and abs(q['native']-q['phase_history'])<1.25
                and q['risk']<.10 and abs(q['rest_ratio'])<.12 and q['glareBody']<.07
                and q['exc']>.045 and q['delta']<1.8 and q['gap_spatial']<.15)
    if (q['phase_conf']<=2.5 or q['phase_last']>=-2.77 or q['frac_future']>=.025 or
            q['witness']<=3. or q['signal']<=4. or q['exc']<=.06 or q['regional']<.03):
        return False
    if (q['glareBody']>=.060 or q['glare']>.080 or q['gap_spatial']>.11 or
            q['support']<.8 or q['evidence']<2):
        return False
    if (q['risk']>.15 or abs(q['rest_ratio'])>.135 or q['phase_std']>.55 or
            q['passed']<1.5 or q['crossed']<1. or q['delta']>1.6):
        return False
    return 1.<elapsed(q)<7.5


def first(history,mode='escalas'):
    last = None
    for r in history:
        m = r['meta']
        if m['reason']:
            continue
        b = dict(m,radius=m['radius_px'])
        match = same(last,b)
        last = b
        q = r.get('extra')
        if not match or not q or not allow(q,r['ref'].get('38c') is not None):
            continue
        t = estimate(q,mode)
        if not 0.<t<=q['end']-.25:
            continue
        scale = max(.28,.5*q['delta'],q['phase_std'],.5*q['frac_sd'],.5*abs(q['f56']-t))
        return dict(at=m['tick'],t90=t,onset=m['onset'],instant=t+m['onset'],
                    contact=m['contact'],radius=m['radius_px'],interval=float(scale*3.15))
    return None
