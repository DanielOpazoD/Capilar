"""Dos velocidades. Aceptar una cifra requiere cambio local y concordancia anatómica."""
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import numpy as np
from banco44 import ROOT
from red44 import hashes
from politica43 import config as reference,decision,visit,DONE,UNKNOWN
from politica41 import same
from contraste42 import conflict


def config():
    file = ROOT/'politica.json'
    expected = (Path(__file__).with_name('congelado44.sha256')).read_text().split()[0]
    cfg = json.loads(file.read_text())
    if sha256(file.read_bytes()).hexdigest()!=expected or cfg['prior']!=reference() or cfg['weights']!=hashes():
        raise ValueError('Cambió el lector respecto al examen.')
    return cfg


def match(m,x,tick):
    if not x or 'net' not in x or tick-x['m']['tick']>2:
        return False
    obs = x['m']
    return same(dict(m,tick=obs['tick']),dict(obs,radius=obs['radius_px']))


def fast_proposal(f,x):
    c,n = x['color'],x['net']
    t = f['t']
    mid = .5*(c['t']+n['tt'])
    if not all(isfinite(v) for block in (c,n,f) for v in block.values()):
        return False
    return (f['end']>=4.50 and f['end']-t>=1. and .55<t<=4.50 and min(f['cross'],t)>f['first']+.20 and
            f['normal']>.63 and f['passage']>.40 and f['empty']<.18 and f['sd']<.38 and
            f['early']>.22 and f['support']>.75 and f['maxgap']<.65 and
            f['contact']>.020 and f['all']>.022 and
            min(c['done'],n['done'])>.66 and abs(t-mid)<1. and abs(c['t']-n['tt'])<1.25)


def fast_time(f,x,weight):
    mid = .5*(x['color']['t']+x['net']['tt'])
    return weight*f['t']+(1.-weight)*mid


def rapid(z,rest,x,tick,cfg):
    key = str(tick)
    if not z or key not in z['clock'] or not match(z['m'],x,tick):
        return None
    f = z['clock'][key]
    if not fast_proposal(f,x):
        return None
    t = fast_time(f,x,cfg['weight'])
    m = z['m']
    # Rechazar referencias muy alejadas y desplazamientos de color extremos.
    distance = np.linalg.norm(np.subtract(m['contact'],x['m']['contact']))
    if distance>.30*min(m['radius'],x['m']['radius_px']) or t<=f['first']+.2 or t>4.50:
        return None
    # La concordancia con el reposo no participa en el cronómetro.
    if key not in rest or key not in z['guard']:
        return None
    v,g = rest[key],z['guard'][key]
    threshold = cfg['limit']
    if not (-.020<v['field']<threshold and v['core']<2*threshold and g['doubt']<.20 and g['upper']<.08):
        return None
    scale = max(.24,f['sd'],f['scale'],.5*abs(x['color']['t']-x['net']['tt']))
    return dict(at=tick,onset=m['onset'],contact=m['contact'],radius=m['radius'],t90=t,
                instant=m['onset']+t,branch='rápido',spread=scale,interval=scale*cfg['factor'])


def clearance(z,rest,x,tick):
    if not z or not match(z['m'],x,tick):
        return None
    k = str(tick)
    if k not in z['guard'] or k not in rest:
        return None
    return rest[k],z['guard'][k]


def combine(out,alt,x,check):
    # Una vía sin acuerdo solo se admite con verificación local independiente.
    disputed = bool(out['event'])!=bool(alt['event'])
    if alt['event'] and (not out['event'] or out['event']['t90']>5.):
        out = alt
    if out['state']!=DONE:
        return out
    abstain = dict(out,state=UNKNOWN,event=None,reason='referencia de tejido insuficiente')
    if disputed and (check is None or conflict(x)):
        return abstain
    if not check:
        return out
    v,g = check
    weak = x.get('signal') and x['signal']['passage']<.75
    if disputed:
        short = out['event']['t90']<=4.5
        if short and not alt['event']:
            return abstain if v['field']>=.014 and v['core']>=.014 else out
        tol = .005 if alt['event'] else .01
        if v['field']>=tol or v['core']>=1.5*tol or g['upper']>=.08 or g['doubt']>=.50:
            return abstain
    if v['field']>(.014 if out['event'] and out['event']['t90']<=4.5 else .010) and (weak or g['upper']>.08 or abs(x['rest'] or 0.)>.12*x['light']['exc']):
        return dict(abstain,reason='color de reposo incompatible')
    return out


def wrong_identity(m,x,e):
    # Fuera de la vía breve se preservan dos localizaciones sucesivas
    # independientes. Se veta un salto de sitio o de comienzo entre ellas y el ancla.
    if e['t90']<=5.:
        return not match(m,x,e['at'])
    separation = np.linalg.norm(np.subtract(m['contact'],e['contact']))
    return separation>.50*min(m['radius'],e['radius']) or abs(m['onset']-e['onset'])>.25


def timeline(seq,z,rest,cfg,mode='44'):
    # 'seq' incluye únicamente visitas calculadas con su propio prefijo.
    scheduled = {x['m']['tick']:x for x in seq}
    history = []
    if not scheduled:
        return
    times = set(scheduled)
    if z:
        times.update(int(k) for k in z['clock'])
    for tick in sorted(times):
        x = scheduled.get(tick)
        current = x if x and 'net' in x else None
        last = history[-1] if history else None
        if x:
            out = visit(x,last,cfg['prior']['prior'])
            alt = decision(x,history,cfg['prior'],'43')
        else:
            out = alt = dict(state=UNKNOWN,event=None,at=tick,reason='sin nueva visita anatómica')
        if current:
            out = combine(out,alt,current,clearance(z,rest,current,tick))
            if out['event'] and z and z['m']['at']<=tick and wrong_identity(z['m'],x,out['event']):
                out = dict(out,state=UNKNOWN,event=None,reason='desacuerdo de identidad o retirada')
        if mode!='sin_rapido' and (current or last):
            e = rapid(z,rest,current or last,tick,cfg)
            if e:
                out = dict(out,at=tick,state=DONE,event=e,reason=e['branch'])
        yield out
        if out['event']:
            return
        if current:
            history.append(current)
