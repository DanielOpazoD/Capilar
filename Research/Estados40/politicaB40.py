"""Combinar propuestas temporales sin transferir la cifra de un lector anterior."""
import json
import numpy as np
from politicaC39 import route
from politica40 import (ROOT,score,confirm,times,policy,UNKNOWN,ACTIVE,STALLED,DONE,EMPTY,
                        LABELS,same,veto)


def plausible(q):
    return (q and q['signal']>3. and q['witness']>1.5 and q['glareBody']<.085
            and q['passed']>-.5 and q['crossed']>-.5)


def sites(pairs):
    prev = raw = None
    extra = False
    for x,row in pairs:
        m = x['m']
        odd = m['tick']%2
        if not odd and not extra:
            continue
        if odd:
            extra = plausible(x.get('q'))
        if 'net' not in x or m['reason']:
            if odd:
                yield x,None,None
            continue
        aligned = (prev is not None and same(dict(prev['m'],radius=prev['m']['radius_px']),
                                             dict(m,radius=m['radius_px'])))
        support = None
        if aligned and plausible(x['q']) and row.get('extra'):
            support = route(raw,row['extra'],row['ref'].get('38c') is not None)
        yield x,prev if aligned else None,support
        if odd:
            prev,raw = x,row.get('extra') if extra else None


def diagnose(x,a):
    if a is None:
        return UNKNOWN
    n,p,q = x['net'],x['light'],x['q']
    last = a['net']
    result = score(x,a)
    if result==EMPTY or q['glareBody']>.10 or p['exc']<.03:
        return result
    # Buscar un reinicio visible en más de una región. Solo importa el pasado.
    if (last['stalled']>.35 and n['debt']>.10 and p['rate']>.027 and p['change']>.055
            and p['swing']<.075 and q['witness']>2.):
        return ACTIVE
    if result==UNKNOWN and (n['stalled']>.67 and n['debt']>.12 and p['support']>.8
            and abs(p['rate'])<.04 and abs(p['change'])<.065 and q['witness']>1.5):
        return STALLED
    if result==DONE and not (last['done']>.64 and n['low']>.66 and n['debt']<.065
                             and abs(p['rate'])<.055 and n['width']<2.):
        return UNKNOWN
    return result


def propose(x,a,earlier):
    if not a or not x['other'] or not plausible(x['q']):
        return None
    n,p,v,q = x['net'],x['light'],x['other'],x['q']
    if (not all(np.isfinite(y) for block in (v,p,n,q) for y in block.values())
            or veto(x) or p['support']<.8 or p['exc']<.045 or n['empty']>.1
            or n['stalled']>.18 or a['net']['stalled']>.5):
        return None
    if (score(x,a)==DONE and x['m']['tick']%2 and confirm(x,a)[0]):
        return 'acuerdo de 40'
    if earlier and (n['done']>.60 and n['debt']<.10 and n['low']>.19
            and q['witness']>2. and n['width']<2.6 and a['net']['done']>.10):
        return 'propuesta contrastada'
    # Recuperar una fase estable aunque no se active la ruta de 39C.
    # Se requiere evidencia posterior de dos vistas en el mismo pulpejo.
    last = a['net']
    if (not veto(a) and .5<p['end']-n['tt']<8. and (x['rest'] is None or abs(x['rest'])<.10*p['exc'])
            and n['low']>.70 and last['done']>.60 and n['debt']<.068 and p['noise']<.045
            and abs(p['rate'])<.055 and q['glareBody']<.06 and v['delta']<2.15
            and v['phase_std']<.65 and v['phase_conf']>2. and v['gap_spatial']<.10
            and abs(n['tt']-last['tt'])<1.65 and abs(n['tt']-v['phase_history'])<1.85
            and q['witness']>3. and q['signal']>4. and n['width']<1.85):
        return 'fase estable'
    return None


def predictors(x):
    base,phase = times(x)
    n,v,p = x['net'],x['other'],x['light']
    center = .50*phase+.35*base+.15*n['tt']
    # Divergencia entre escalas, forma de recuperación, déficit residual y deriva.
    features = [
        (center-10.)/5.,max(0.,center-12.)/2.,
        n['tt']-center,v['f56']-center,v['direct']-center,v['fraction']-center,
        (p['fit']-center)/6.,p['rate']/.04,p['change']/.08,
        n['debt']/.06,n['fall']/.05,n['sd'],p['exc']/.12,
        x['q']['glareBody']/.05,v['delta'],n['width']]
    return center,np.clip(features,-2.,2.)


def clock(x,params):
    center,features = predictors(x)
    if params and params.get('deficit'):
        w = min(1.,max(0.,(center-11.5)/3.))
        center += w*min(1.5,.35+11.*x['net']['debt'])
    elif params:
        offset = params['bias']+np.dot(params['weights'],features)
        center += float(np.clip(offset,-1.2,1.8))
    return center


def spread(x):
    v,n = x['other'],x['net']
    t,_ = predictors(x)
    return max(.35,v['phase_std'],.5*v['delta'],.5*abs(t-n['tt']),.50*n['sd'])


def timeline_b(pairs,cfg):
    event = None
    for x,a,prior in sites(pairs):
        tick = x['m']['tick']
        state = diagnose(x,a) if event is None else DONE
        branch = propose(x,a,prior) if event is None else None
        reason = LABELS[state] if state!=UNKNOWN else ('estado ambiguo' if a else 'sin continuidad anatómica')
        if branch:
            t = clock(x,cfg['params'])
            m = x['m']
            if state not in (STALLED,ACTIVE,EMPTY) and .25<t<x['light']['end']-.25:
                event = dict(at=tick,t90=t,onset=m['onset'],instant=m['onset']+t,contact=m['contact'],
                             branch=branch,radius=m['radius_px'],interval=cfg['factor']*spread(x))
        if event:
            state,reason = DONE,event['branch'] if event['at']==tick else 'cifra fijada'
        elif state==DONE:
            reason = 'incertidumbre del cruce'
        yield dict(at=tick,state=state,reason=reason,observed=a is not None,event=event)


def config():
    from hashlib import sha256
    from pathlib import Path
    file = ROOT/'politicaB.json'
    expected = (Path(__file__).parent/'congeladoB40.sha256').read_text().split()[0]
    cfg = json.loads(file.read_text())
    if sha256(file.read_bytes()).hexdigest()!=expected or policy()['hashes']!=cfg['hashes']:
        raise ValueError('Política distinta de la evaluada')
    return cfg
