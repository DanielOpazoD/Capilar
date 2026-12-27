"""Decisión a partir de señales observables. La rama adicional no modifica las cifras de 36."""
from functools import lru_cache
from hashlib import sha256
import json
import math
from banco37 import ROOT
from observar36 import ROOT as PREV
import politica36
import pasado37
import reloj37


def hashes():
    files = [ROOT/'pesos'/f'{tag}-{s}.pt' for tag, seeds in
             [('local', reloj37.SEEDS), ('pasado', pasado37.SEEDS)] for s in seeds]
    files.append(PREV/'politica.json')
    return {path.name: sha256(path.read_bytes()).hexdigest() for path in files}


@lru_cache(1)
def policy():
    politica36.load()
    p = json.loads((ROOT/'politica.json').read_text())
    if p['hashes'] != hashes():
        raise ValueError('Los pesos cambiaron desde la selección')
    return p


def filter_base(q, base):
    if q.get('reason') or base['status'] == 'sin evidencia suficiente de recuperación local':
        return 'identidad o señal'
    if q['passed'] < 3. or q['crossed'] < 2. or q['future'] >= .08:
        return 'cruce no confirmado'
    if base['uncertainty'] > .85 or q['glareBody'] >= .065:
        return 'dispersión o reflejo'
    return ''


def check(q, margin):
    return (q.get('agreement') and q['excursion'] > .075 and q['gap'] < .025
            and abs(q['gap']) <= margin*q['excursion'])


def decision(q, z, p, mode='principal'):
    base = politica36.decision(q, politica36.load())
    if 'final' in base:
        return dict(base, route='36')
    def reject(reason):
        return dict(status=base['status'], route='abstención', reason=reason)
    reason = filter_base(q, base)
    if reason:
        return reject(reason)
    if mode not in ('principal', 'estricto', 'sin_reposo'):
        raise ValueError(mode)
    if mode != 'sin_reposo' and not check(q, p['strict'] if mode == 'estricto' else p['rest']):
        return reject('color final incompatible o reposo ausente')
    if not z or not all(math.isfinite(v) for v in z.values()):
        return reject('reloj adicional no disponible')
    if (z['local_pass'] < 2. or z['past_pass'] < 1.6 or z['past_signal'] <= 2.
            or z['past_debt'] >= -2.6 or z['local_signal'] <= 4.
            or z['local_phase'] <= 0. or z['past_time'] <= 0.):
        return reject('sin doble confirmación del cruce')
    # Ancla nativa, apoyo multiescala y cruce monotónico de fase.
    ref = .5*(q['time']+q['history'])
    peak = (z['local']+z['scaled']+z['local_phase'])/3.
    value = (1.-p['mix'])*ref + p['mix']*peak
    if not 5.50 <= value < q['end'] - 1.5:
        return reject('fuera del intervalo de apoyo')
    # Se exigen dos verificaciones distintas según el reflejo observado.
    clean = (q['glareBody'] < .030 and z['width'] < 1.25
             and abs(value-z['past_time']) < 1.)
    stable = (base['uncertainty'] < .75 and z['width'] < 1.15
              and z['drift'] <= .18 and z['seeds'] < .32)
    if not (clean or stable):
        return reject('sin concordancia temporal')
    spread = max(base['uncertainty'], .5*z['width'], abs(value-ref))
    return dict(status='medido', final=value, route='luz baja' if clean else 'estabilidad',
                uncertainty=spread, radius=spread*p.get('factor', 1.))
