"""Primera confirmación vinculante. No se reabre el evento al recibir más cuadros."""
import math
from hashlib import sha256
from functools import lru_cache
import json
import numpy as np
from prefijos39 import ROOT
from evidencia39 import candidates,pair
from intermedio39 import revisit
import politica38
from banco38 import ROOT as SOURCE


def hashes():
    return {p.name:sha256(p.read_bytes()).hexdigest() for p in (ROOT/'arboles.npz',SOURCE/'politica.json')}


@lru_cache(1)
def policy():
    politica38.policy()
    cfg = json.loads((ROOT/'politica.json').read_text())
    if cfg['hashes']!=hashes():
        raise ValueError('Modelo distinto del evaluado')
    return cfg


def confirmations(history,extra=()):
    # La visita adicional siempre se contrasta con el instante que la motivó.
    # Nunca cambia la comparación entre dos visitas ordinarias.
    regular = {q['tick']:q for q in history}
    inter = {q['tick']:q for q in extra}
    last = None
    for t,b in sorted(regular.items()):
        item = pair(last,b)
        if item is not None:
            yield item
        if t+1 in inter:
            item = pair(b,inter[t+1])
            if item is not None:
                yield item
        last = b


def native(q,p):
    # Conservar el reloj corto si supera su filtro original, dos localizaciones y veto óptico.
    if not p.get('native',False):
        return False
    dispersion = .5*q['std']+.3*abs(q['time']-q['history'])+.2*abs(q['time']-q['old'])
    return (q['native']<9.15 and q['clock']<9.7 and dispersion<=.60
            and .6*q['signal']+.4*q['witness']>6. and q['min_signal']>2.5
            and q['min_witness']>1.8 and q['signal']>3. and q['passed']>2.
            and q['crossed']>1.25 and q['future']<.1 and q['steady']+q['plateau']>=-4.
            and .45<q['end']-q['native']<8. and q['d_native']<1.25
            and q['peak_glare']<.065 and q['glare']<.070 and q['risk']<.10
            and abs(q['rest_ratio'])<.2 and q['min_exc']>.045 and q['min_regional']>.025)


def reason(q,p):
    if not all(math.isfinite(v) for k,v in q.items() if k!='contact'):
        return 'faltan observaciones'
    if native(q,p):
        return ''
    if (q['min_signal']<p['signal'] or q['min_witness']<p['witness'] or q['min_support']<.8
            or q['min_exc']<.055 or q['min_regional']<.035 or q['min_evidence']<2):
        return 'débil cambio local en el pulpejo'
    if (q['peak_glare']>p['glare'] or q['glare']>p['flash'] or q['gap_spatial']>p['spatial']):
        return 'reflejo o desacuerdo entre zonas'
    if not -p['rest']<q['rest_ratio']<p['rest'] or q['risk']>p['risk']:
        return 'recuperación incompleta o color distinto del reposo'
    if q['phase_last']>-p['debt'] or q['phase_conf']<p['confirm'] or q['frac_future']>p['future']:
        return 'cruce todavía incierto'
    if not p['delay']<=q['elapsed']<=p['max_delay'] or q['phase_std']>p['scatter']:
        return 'fase inestable o sin apoyo temporal'
    if q['clock']<9.5 and (q['d_native']>1. or abs(q['native']-q['clock'])>1.25):
        return 'el reloj corto y la fase difieren'
    if q['delta']>p['range'] or q['drift']>p['change']:
        return 'estimaciones discordantes'
    return ''


def estimate(q,p):
    # El veto por reposo no debe seleccionar otro estimador con una cifra distinta.
    if q['clock']<9.7:
        return q['native']
    long = p['weight']*q['compact']+(1.-p['weight'])*q['phase_history']
    # Corrección continua del sesgo temprano, acotada en segundos.
    long += p['advance']*min(1.,max(0.,(4.5-q['elapsed'])/2.5))
    mix = min(1.,max(0.,(q['clock']-9.7)/.8))
    return (1.-mix)*q['native']+mix*long


def lock(q,p):
    if reason(q,p):
        return None
    t = float(estimate(q,p))
    if not 0.<t<=q['end']-.25:
        return None
    # Banda descriptiva, sin probabilidades clínicas asociadas.
    scale = max(.28,.5*q['delta'],q['phase_std'],.5*q['frac_sd'],.35*q['drift'])
    return dict(t90=t,onset=q['onset'],instant=q['onset']+t,at=q['tick'],
                contact=q['contact'],radius=q['radius'],spread=float(scale),
                interval=float(scale*p.get('factor',1.)),risk=q['risk'])


def first(pairs,cfg):
    for q in pairs:
        z = lock(q,cfg)
        if z is not None:
            return z
    return None


def histories(ordinary,additional):
    if len(ordinary)!=len(additional):
        raise ValueError('Desfase entre visitas')
    # Comprobar que el criterio para solicitar una visita no conoce el futuro.
    for seq,rechecks in zip(ordinary,additional,strict=True):
        allowed = {v['meta']['tick']+1 for v in seq if revisit(v)}
        if not all(v['meta']['tick'] in allowed for v in rechecks):
            raise ValueError('Revisión intermedia no solicitada')
    a,b = candidates(ordinary),candidates(additional)
    return [list(confirmations(x,y)) for x,y in zip(a,b,strict=True)]
