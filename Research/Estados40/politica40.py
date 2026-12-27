"""Estado del pulpejo y decisión de cronometrar, dos preguntas distintas."""
from math import isfinite
from statistics import median
import json
from banco40 import ROOT
from representacion40 import ACTIVE,DONE,STALLED,EMPTY,LABELS
from evidencia39 import same

UNKNOWN = 4


def series(seq):
    # Solo visitas regulares. La decisión del lector anterior nunca agenda una visita de 40.
    prev = None
    for x in seq:
        m = x['m']
        if m['tick']%2==0:
            continue
        if 'net' not in x or m['reason']:
            yield x,None
            continue
        a = dict(m,radius=m['radius_px'])
        aligned = prev is not None and same(dict(prev['m'],radius=prev['m']['radius_px']),a)
        yield x,prev if aligned else None
        prev = x


def veto(x):
    gap = x['rest']
    return gap is not None and (not isfinite(gap) or abs(gap)>.12*max(.045,x['light']['exc']))


def score(x,a):
    n,p,q = x['net'],x['light'],x['q']
    last = a['net']
    if not all(isfinite(z) for f in (n,p,q,last) for z in f.values()):
        return UNKNOWN
    if n['empty']>.65 or (q['signal']<-2. and q['witness']<-1.5):
        return EMPTY
    if p['exc']<.025 or p['support']<.75 or q['glareBody']>.11:
        return UNKNOWN
    # Las dos ventanas próximas pueden aportar hasta unos cuatro segundos de cambio.
    flat = abs(p['change'])<.085 and abs(p['rate'])<.045
    plateau = last['stalled']>.22 or (abs(a['light']['rate'])<.055 and n['stalled']>.75)
    if n['stalled']>.5 and n['debt']>.105 and flat and plateau:
        return STALLED
    if n['active']>.53 and n['debt']>.10 and (n['fall']>.012 or p['change']>.035):
        return ACTIVE
    # La asíntota libre es poco identificable con pocas muestras. Solo corroborar
    # actividad residual cuando el ajuste es estrecho y aún se aprecia pendiente.
    moving = (p['wide']<4. and p['resid']<.05 and p['tail']>.11 and p['rate']>.025)
    if (n['done']>.76 and n['low']>.40 and n['debt']<.085 and n['passage']>0.
            and last["done"]>.16 and n["sd"]<1.4 and q["glareBody"]<.08
            and q['witness']>2. and q['signal']>3.
            and not moving and not veto(x)):
        return DONE
    return UNKNOWN


def multi(x):
    # Misma condición posterior independientemente del veto del lector previo.
    q = x['q']
    return (q['signal']>4. and q['witness']>3. and q['glareBody']<.06
            and q['glare']<.08 and q['passed']>-.5 and q['crossed']>-.5)


def times(x):
    v,q = x['other'],x['q']
    mid = median([v['compact'],v['phase_history'],v['fraction']])
    short = .375*(q['time']+q['history'])+.25*v['phase_history']
    long = .3*v['compact']+.35*v['phase_history']+.15*v['f56']+.2*v['direct']
    w = min(1.,max(0.,(mid-8.)/2.))
    base = (1.-w)*short+w*long
    # El tiempo no usa el color previo, el largo del archivo ni el instante de decisión.
    return base,.45*base+.55*v['phase_history']


def confirm(x,a):
    n,p,q,v = x['net'],x['light'],x['q'],x['other']
    if (not multi(x) or not v or not all(isfinite(z) for z in v.values())
            or p['exc']<=.05 or p['support']<.80 or v['gap_spatial']>.125):
        return None,'señal regional insuficiente'
    last = a['net']
    base,clock = times(x)
    drift = abs(last['tt']-n['tt'])
    gap = abs(base-n['tt'])
    # Evitar extrapolar una cifra a partir de una pausa. Se requiere progreso
    # tras un estancamiento y acuerdo entre escalas para localizar el cruce.
    if last['stalled']>.45 or not .25<clock<p['end']-.25:
        return None,'falta corroborar la recuperación'
    supported = (n['sd']<1.15 and n['width']<1.9 and v['phase_std']<.60 and v['delta']<1.8
                 and gap<1.75 and drift<1.75 and v['phase_conf']>2. and .50<p['end']-n['tt']<8.)
    stable = (n['done']>.90 and last['done']>.5 and n['low']>.5 and n['debt']<.07
              and p['exc']>.055 and q['signal']>5. and q['glareBody']<.045
              and v['phase_std']<.55 and v['delta']<1.65 and v['phase_conf']>2.3
              and v['gap_spatial']<.09 and gap<2. and p['noise']<.030 and .7<p['end']-base<11.5
              and (x['rest'] is None or abs(x['rest'])<.10*p['exc']))
    if not (supported or stable):
        return None,'incertidumbre del cruce'
    branch = 'relojes concordantes' if supported else 'confirmación sostenida'
    m = x['m']
    spread = max(.30,.50*v['delta'],v['phase_std'],.5*gap,.5*n['sd'])
    return dict(at=m['tick'],onset=m['onset'],instant=m['onset']+clock,t90=clock,branch=branch,
                contact=m['contact'],radius=m['radius_px'],spread=spread),branch


def timeline(seq,cfg):
    event = None
    for x,prior in series(seq):
        tick = x['m']['tick']
        if event:
            status,reason = DONE,'cifra fijada'
        elif prior is None:
            status,reason = UNKNOWN,'sin continuidad anatómica' if 'net' in x else 'sin observación válida'
        else:
            status = score(x,prior)
            reason = LABELS[status] if status!=UNKNOWN else 'estado ambiguo'
            if status==DONE:
                event,reason = confirm(x,prior)
                if event:
                    event['interval'] = cfg['factor']*event['spread']
            elif status==UNKNOWN and x['net']['done']>.76 and veto(x):
                reason = 'color final incompatible con el reposo'
        yield dict(at=tick,state=status,reason=reason,event=event,observed=prior is not None)


def first(seq,cfg):
    return next((v['event'] for v in timeline(seq,cfg) if v['event']),None)


def policy():
    import politica39
    from inferir40 import hashes
    politica39.policy()
    cfg = json.loads((ROOT/'politica.json').read_text())
    if hashes()!=cfg['hashes']:
        raise ValueError('Los tres pesos deben corresponder a esta evaluación')
    return cfg
