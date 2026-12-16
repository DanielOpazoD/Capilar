"""Corroborar el final con el lector previo, una segunda vista o la concordancia entre escalas."""
from math import isfinite
from statistics import median
from politicaB39 import clocks,allow,estimate
from evidencia39 import same


def route(prev,q,verified):
    if not all(isfinite(x) for x in q.values()):
        return None
    center = median(clocks(q))
    delay = q['end']-center
    if (q['exc']<.045 or q['regional']<.025 or q['support']<.8 or q['glareBody']>.07
            or q['glare']>.08 or q['gap_spatial']>.105):
        return None
    if (q['phase_conf']<2. or q['phase_last']>-2.65 or q['frac_future']>.035
            or q['risk']>.20 or q['delta']>2.8):
        return None
    gap = abs(q['rest_ratio'])
    if verified:
        if (gap<.135 and .4<delay<12. and (center>9. or abs(q['native']-center)<1.25)):
            return 'lector anterior'
        if (q['native']<=8. and center<=8.5 and gap<=.17 and .4<delay<6.
                and abs(q['native']-center)<.7):
            return 'reloj corto'
    accepted = allow(q,verified)
    if (accepted and gap<.10 and q['risk']<.06 and abs(q['f56']-q['phase_history'])<1.6
            and q['delta']<1.5):
        return 'escalas'
    if not prev or not all(isfinite(x) for x in prev.values()):
        return None
    if (abs(prev['rest_ratio']+q['rest_ratio'])>=.235 or abs(prev['rest_ratio'])>=.21
            or prev['witness']<=2. or prev['exc']<=.04 or abs(median(clocks(prev))-center)>=1.8):
        return None
    if accepted:
        return 'dos visitas'
    if (q['phase_std']<=.5 and q['delta']<=1.6 and q['witness']>3. and q['signal']>3.5
            and q['crossed']>1. and q['passed']>1.5 and q['risk']<.13 and q['phase_conf']>2.35
            and prev['risk']<.45 and abs(prev['f56']-q['f56'])<1.25 and 1.<delay<8.
            and center>8. and gap<.135):
        return 'fase sostenida'
    return None


def continuous(q):
    # Suavizar la transición entre el reloj nativo y las velocidades comprimidas.
    center = median(clocks(q))
    w = max(0.,min(1.,(center-8.5)/2.))
    long = .30*q['compact']+.35*q['phase_history']+.15*q['f56']+.20*q['direct']
    long += .35*min(1.,max(0.,(7.-q['end']+center)/3.))
    return (1.-w)*q['native']+w*long


def timing(q,prior,style):
    if style=='continuo':
        return continuous(q)
    if style=='escalas':
        return estimate(q)
    if style!='combinado':
        raise ValueError(style)
    return .5*(prior if prior is not None else continuous(q))+.5*estimate(q)


def first(history,style='combinado'):
    last,previous = None,None
    for row in history:
        m = row['meta']
        if m['reason']:
            continue
        b = dict(m,radius=m['radius_px'])
        ok = same(last,b)
        prev,previous,last = previous,row.get('extra'),b
        q = previous
        if not ok or not q:
            continue
        prior = row['ref'].get('38c')
        branch = route(prev,q,prior is not None)
        if not branch:
            continue
        t = timing(q,prior,style)
        if not 0.<t<q['end']-.25:
            continue
        spread = max(.28,.5*q['delta'],q['phase_std'],.5*q['frac_sd'],.5*abs(q['f56']-t))
        return dict(at=m['tick'],onset=m['onset'],instant=t+m['onset'],t90=t,branch=branch,
                    contact=m['contact'],radius=m['radius_px'],interval=3.15*spread)
    return None
