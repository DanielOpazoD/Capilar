"""Contraste de evidencia temporal y espacial. Todas las ramas respetan las propuestas de 41C."""
from math import isfinite
import numpy as np
from politica41 import visit,aligned,UNKNOWN,DONE
from salvaguarda41 import timeline as ref
from contraste42 import conflict,selective

WINDOW = 5.
DEBT = .05
SPEED = .008


def phase(series):
    if not series:
        return 'corta'
    t,d,u = np.asarray(series,dtype=float).T
    keep = (t>=t[-1]-WINDOW)&np.isfinite(d)&np.isfinite(u)
    t,d,u = t[keep],d[keep],u[keep]
    if len(t)<4:
        return 'corta'
    if np.median(d)<=DEBT:
        return 'saldada'
    i,j = np.triu_indices(len(t),1)
    rate = float(np.median((u[j]-u[i])/(t[j]-t[i])))
    return 'baja' if rate<=-SPEED else 'meseta'


def signal(x):
    c,n,e = x['color'],x['net'],x['light']['exc']
    if not isfinite(e) or e<=0.:
        return (x['m']['tick'],float('nan'),float('nan'))
    # Ambos colores están expresados en ln(G/R). La escala de cambio es un proxy de amplitud.
    return (x['m']['tick'],max(c['debt'],n['debt'],c['gap']/e),(c['observed']-c['spatial'])/e)


def block(v,reason):
    return dict(v,event=None,state=UNKNOWN,blocked=True,reason=reason)


def guarded(seq,cfg,hybrid=False):
    prev = None
    locked = False
    series = []
    for x in seq:
        if 'net' in x:
            if not aligned(prev,x):
                series = []
            series.append(signal(x))
        out = visit(x,prev,cfg)
        if out['event']:
            stage = phase(series)
            locked |= stage=='meseta'
            release = stage=='saldada' or (stage=='baja' and not locked)
            if hybrid:
                # La referencia aislada puede fluctuar. Confirmar una meseta dudosa
                # con déficit residual y desacuerdo. Conservar el veto de ambos relojes.
                n,c = x['net'],x['color']
                danger = max(n['debt'],c['debt'])>=.07 or abs(n['tt']-c['t'])>=1.
                release = (release or not danger) and not conflict(x)
            if not release:
                reason = 'meseta previa' if stage=='baja' else stage
                if hybrid and conflict(x):
                    reason = 'discrepancia entre relojes y color'
                out = block(out,reason)
        yield out
        if out['event']:
            return
        if 'net' in x:
            prev = x


def fixed(seq,cfg):
    # Placebo de tiempo. No aporta evidencia y conserva el cruce original.
    first = None
    visits = iter(seq)
    for v in ref(visits,cfg):
        if v['event']:
            first = v
            break
        yield v
    if first is None:
        return
    target = first['at']+WINDOW
    yield block(first,'espera fija')
    for x in visits:
        tick = x['m']['tick']
        if tick>=target:
            yield dict(first,at=tick,event=dict(first['event'],at=tick))
            return
        yield dict(block(first,'espera fija'),at=tick)


def twice(seq,cfg):
    prev = prior = None
    for x in seq:
        v = visit(x,prev,cfg)
        eligible = v['event'] is not None
        if eligible and not aligned(prior,x):
            v = block(v,'espera de la segunda visita')
        prior = x if eligible else None
        yield v
        if v['event']:
            return
        if 'net' in x:
            prev = x


def reject(seq,cfg):
    for x in seq:
        yield dict(at=x['m']['tick'],event=None,state=UNKNOWN)


def timeline(seq,cfg):
    yield from guarded(seq,cfg,hybrid=True)


READERS = {'41C':ref,'42':timeline,'42F':guarded,'42A':selective,'espera':fixed,'doble':twice,'ninguno':reject}
