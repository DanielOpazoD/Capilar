"""Corrección de reloj con la admisión de 37 intacta. Confirmación opcional solo de veto."""
from functools import lru_cache
from hashlib import sha256
import json
import math
import numpy as np
from observar38 import ROOT
from banco37 import ROOT as PREV
import politica37
import fraccion38
import fase38


def hashes():
    files = [ROOT/'pesos'/f'{family}-{seed}.pt' for family,seeds in
             [('fraccion',fraccion38.SEEDS),('fase',fase38.SEEDS)] for seed in seeds]
    files.append(PREV/'politica.json')
    return {p.name:sha256(p.read_bytes()).hexdigest() for p in files}


@lru_cache(1)
def policy():
    politica37.policy()
    p = json.loads((ROOT/'politica.json').read_text())
    if hashes()!=p['hashes']:
        raise ValueError('Los pesos no corresponden a esta evaluación')
    return p


def ramp(t,low,width):
    return min(1.,max(0.,(t-low)/width))


def correct(old,v,p):
    # Los tres relojes se devuelven a segundos desde el mismo origen.
    clocks = [v['fraction'],v['phase_history'],v['compact']]
    center = sum(clocks)/3.
    # Aplicar la corrección gradualmente. La evidencia conjunta puede activarla
    # aunque 37 se haya quedado corto, sin recibir la etiqueta del generador.
    reliability = max(ramp(old,p['onset'],p['span']),ramp(min(clocks),p['consensus'],1.))
    mix = reliability*ramp(old,7.8,1.)
    delta = np.clip(center-old,-1.5,5.)
    t = min(old+mix*float(delta),v['end']-.10)
    return t,mix,float(np.std(clocks))


def confirm(v,p):
    if v['frac_future']>p['future']:
        return 'la rama de fracción aún admite un cruce futuro'
    if v['phase_conf']<=p['confidence'] or v['phase_last']>=p['debt']:
        return 'el color aún puede estar recuperándose'
    return ''


def decision(baseline,v,p,*,require=False):
    if 'final' not in baseline:
        return dict(status=baseline.get('reason',baseline['status']),route='abstención de 37')
    if not v or not all(math.isfinite(a) for a in v.values()):
        return dict(status='reloj no disponible',route='abstención')
    t,mix,scatter = correct(baseline['final'],v,p)
    if not 0.<t<=v['end']:
        return dict(status='estimación fuera del registro',route='abstención')
    spread = max(.15,baseline['uncertainty'],mix*.65*scatter,mix*.55*v['frac_sd'])
    radius = spread*p.get('factor',1.)
    warning = confirm(v,p)
    if require and warning:
        return dict(status=warning,route='sin confirmación')
    return dict(status='medido',route='corregida' if mix else 'original',final=t,
                confirmed=not warning,warning=warning,weight=mix,spread=spread,radius=radius)


def constant(old,v,p):
    # Comparador controlado. La misma regla para toda la muestra, sin mirar la verdad.
    return min(old+p['shift']*ramp(old,p['onset'],p['span']),v['end']-.10)
