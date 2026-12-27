"""Una sola decisión irreversible por prefijo. Ningún campo de verdad entra aquí."""
from functools import lru_cache
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
from banco45 import ROOT
from entradas45 import prior,seal
from arbol45 import load,infer,digest
from politica44 import timeline as baseline,DONE,UNKNOWN

SLOW = 'avance del pulpejo'


@lru_cache(None)
def config():
    source = ROOT/'regla.json'
    cfg = json.loads(source.read_text())
    expected = Path(__file__).with_name('congelado45.sha256').read_text().split()[0]
    if (sha256(source.read_bytes()).hexdigest()!=expected or cfg['input']!=seal()
            or cfg['trees']!=digest() or cfg['previous']!=prior()):
        raise ValueError('El modelo no coincide con el lector sellado.')
    return cfg


def veto(v,limit):
    # Puede descartar una propuesta. Nunca modifica su fecha, el 90 % ni su escala.
    rest,g,d = v['veto'],v['guard'],v['data']
    if not rest or not g:
        return True
    bound = min(.012,limit*d['amp'])
    return not (bound>0 and -.020<rest['field']<bound and rest['core']<2*bound
                and g['upper']<.08 and g['doubt']<.50)


def allow_legacy(v,cfg):
    if not v:
        return False
    d = v['data']
    return (v['score']>=cfg['legacy'] and d['amp']>.035 and d['loc']<=.5
            and d['onset']<=.16 and d['p']>=.50 and d['halt']<.45
            and not veto(v,cfg['rest_old']))


def proposal(v,cfg):
    d = v['data']
    # El bosque por sí solo no demuestra que el tejido siguió cambiando.
    if not (v['score']>=cfg['pass'] and 5.<=v['t'] and 2.<=v['end']-v['t']<=cfg['lag']
            and d['loc']<=.50 and d['onset']<=.16 and d['amp']>.04 and d['early']>.26
            and d['rank_rho']>.30 and d['support']>.74 and d['gap']<1.30
            and d['p']>.72 and d['halt']<.22 and d['front']>cfg['min_change']
            and d['beyond']>-.006 and d['fase_passage']>.66 and d['agree']<cfg['agreement']
            and d['red_sd']<2.2 and d['color_sd']<1.6 and d['calidad_std']<cfg['scatter']
            and abs(d['signal'])<cfg['clock']):
        return None
    t = v['t']+cfg['color']*d['color']+cfg['shift']*v['correction']
    if not isfinite(t) or t<=4.50 or t>=v['end']-1.:
        return None
    scale = max(.45,.055*t,.45*d['agree'],.5*d['red_sd'],.5*d['color_sd'],.35*abs(d['signal']))
    return dict(at=v['at'],t90=t,branch=SLOW,spread=scale,interval=scale*cfg['factor'])


def decisions(original,views,cfg,mode='45'):
    # Visitas ordenadas. Un veto no autoriza a repetir sin nueva evidencia.
    old = original['at'] if original else None
    by_time = {v['at']:v for v in views}
    schedule = set(by_time)
    if old is not None:
        schedule.add(old)
    pending = None
    for tick in sorted(schedule):
        v = by_time.get(tick)
        if tick==old and (original['t90']<=5. or allow_legacy(v,cfg)):
            yield tick,original,original['branch']
            return
        reason = 'cruce al 90 % sin confirmar'
        if v and mode!='solo_veto':
            candidate = proposal(v,cfg)
            if candidate:
                # Mantener la fecha propuesta en visitas compatibles, aunque el
                # veto por reposo se levante más tarde. Sin prolongarla en un hueco.
                if (not pending or tick-pending['at']>3 or
                        abs(candidate['t90']-pending['t90'])>.50):
                    pending = candidate
                if not veto(v,cfg['rest']):
                    yield tick,dict(pending,at=tick,proposed=pending['at']),SLOW
                    return
                reason = 'sin confirmación independiente de color'
            else:
                pending = None
                if v['data']['halt']>.55 and v['data']['now']>.10:
                    reason = 'posible detención antes del 90 %'
        yield tick,None,reason


def decide(original,views,cfg,mode='45'):
    return next((e for _,e,_ in decisions(original,views,cfg,mode) if e),None)


def observations(seq,inputs):
    views = []
    for x in seq:
        at = x['m']['tick']
        k = str(at)
        cand = inputs['candidates'].get(k)
        if cand:
            guard = (inputs['w'] or {}).get('guard',{}).get(k)
            views.append(dict(cand,at=at,veto=inputs['rest'].get(k),guard=guard))
    infer(views,load())
    return views


def timeline(path,views,m,cfg,mode='45'):
    if not path:
        return
    history = {v['at']:v for v in path}
    changes = {k:(e,r) for k,e,r in decisions(path[-1]['event'],views,cfg,mode)}
    for tick in sorted(set(history)|set(changes)):
        step = history.get(tick)
        e,reason = changes.get(tick,(None,None))
        if e:
            if e['branch']==SLOW:
                assert m and m['at']<=tick
                e = dict(e,onset=m['onset'],contact=m['contact'],radius=m['radius'],
                         instant=m['onset']+e['t90'])
            yield dict(at=tick,event=e,state=DONE,reason=reason)
            return
        if step and step['state']!=DONE and not step['event']:
            yield dict(step,reason=reason) if reason and reason!='cruce al 90 % sin confirmar' else step
        else:
            yield dict(at=tick,state=UNKNOWN,reason=reason or 'falta evidencia de cruce',event=None)


def process(seq,inputs,cfg):
    path = list(baseline(seq,inputs['w'],inputs['rest'],cfg['previous']))
    return list(timeline(path,observations(seq,inputs),inputs['m'],cfg))
