"""Decidir con el prefijo recibido. El estimador de tiempo solo observa información posretirada."""
from math import isfinite
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from red41 import ROOT,hashes
from politica40 import times,UNKNOWN,DONE,STALLED,ACTIVE,EMPTY,same,LABELS
from politicaB40 import diagnose
from politicaC40 import config as prior_config


def aligned(last,x):
    if not last or 'net' not in x:
        return False
    a,b = last['m'],x['m']
    return same(dict(a,radius=a['radius_px']),dict(b,radius=b['radius_px']))


def proposal(x,last,rule):
    if not last or 'net' not in x or not x['other']:
        return None
    c,p,n,q,v = (x[k] for k in ('color','light','net','q','other'))
    before = last['color']
    if not all(isfinite(z) for block in (c,p,n,q,v,before,last['net']) for z in block.values()):
        return None
    exc = p['exc']
    # El reposo sólo puede vetar. Sin una escala de cambio no hay comprobación de color.
    if not (exc>.04 and p['support']>.8 and x['rest'] is not None and abs(x['rest'])<=.16*exc
            and n['stalled']<.19 and n['empty']<.15 and c['absent']<.10
            and c['done']>.60 and c['debt']<.10 and abs(c['gap'])<.145*exc
            and c['optical_sd']<.16*exc and q['glareBody']<.095):
        return None
    if x['baseline']:
        return 'color y fase 40C'
    if rule=='confirmar':
        return None
    # Rama adicional. Se exige reproducibilidad anatómica y acuerdo de color en dos visitas.
    if not (exc>.05 and q['witness']>2.5 and q['signal']>3.5 and q['glareBody']<.08
            and q['glare']<.09 and abs(x['rest'])<.12*exc and n['done']>.72 and n['debt']<.085
            and c['done']>.82 and c['low']>.67 and c['debt']<.075 and c['passed']>.73
            and abs(c['gap'])<.10*exc and c['optical_sd']<.11*exc and before['done']>.42
            and last['net']['done']>.36 and last['net']['stalled']<.35
            and abs(c['t']-n['tt'])<2. and abs(c['t']-times(x)[0])<2.75):
        return None
    if rule=='estricta' and not (c['low']>.80 and n['debt']<.07 and before['done']>.60
            and n['sd']<1.35 and abs(c['t']-times(x)[0])<1.75 and v['phase_std']<.90):
        return None
    if rule=='reciente' and not (n['width']<1.95 and c['low']>.76 and n['debt']<.075
            and 0.<p['end']-clock(x,None)<6. and spread(x,clock(x,None))<=1.10):
        return None
    if rule=='precisa' and not (spread(x,clock(x,None))<=.75 and n['width']<1.55
            and c['loc_sd']<2.45 and p['end']-c['t']<9.):
        return None
    return 'color y continuidad'


def predictors(x):
    c,p,n,v = (x[k] for k in ('color','light','net','other'))
    base = times(x)[0]
    anchor = x['baseline']['t90'] if x['baseline'] else base
    center = .60*anchor+.25*c['t']+.15*n['tt']
    # Usar el ajuste óptico como comprobación débil, nunca como cronómetro autónomo.
    f = x.get('profile')
    weight = 0. if not f else min(1.,1.5/max(.1,f['sd']),.06/max(.01,f['error']))
    y = [1.,(center-10.)/5.,max(0.,center-12.)/4.,n['tt']-center,c['relative']-center,
         v['phase_history']-center,v['f56']-center,v['direct']-center,
         (c['gap']/p['exc']-.05)/.05,(c['debt']-.04)/.04,(n['debt']-.04)/.04,
         (p['exc']-.12)/.06,p['rate']/.035,p['change']/.06,(c['rel_sd']-1.2)/.6,
         (n['width']-1.3)/.8,weight*(f['mean']-center)/3. if f else 0.,
         weight*(f['limit']-c['limit'])/c['optical_sd'] if f else 0.]
    return center,np.clip(y,-2.,2.)


def clock(x,beta):
    mid,z = predictors(x)
    if beta is None:
        return mid
    corrected = mid+float(np.clip(z@beta,-1.45,1.85))
    return corrected if .25<corrected<x['light']['end']-.25 else mid


def spread(x,t):
    c,p,n = (x[k] for k in ('color','light','net'))
    return max(.35,c['sd'],.55*c['rel_sd'],.5*n['sd'],.5*abs(t-times(x)[0]),
               .5*abs(t-c['t']),.5*abs(t-n['tt']),.45*t*c['optical_sd']/p['exc'])


def evidence(x,factor):
    c = x['color']
    return dict(limit=c['limit'],observed=c['observed'],radius=c['optical_sd']*factor,
                gap=c['gap'],spatial=c['spatial'],debt=c['debt'])


def visit(x,prev,cfg):
    m = x['m']
    last = prev if aligned(prev,x) else None
    phase = diagnose(x,last) if last else UNKNOWN
    optical = evidence(x,cfg['optical']['factor']) if 'net' in x else None
    if phase==DONE and (x['color']['done']<.60 or x['color']['debt']>=.10):
        phase = UNKNOWN
    reason = ('incertidumbre del cruce' if phase==DONE else
              'sin continuidad anatómica' if not last else LABELS[phase])
    event = None
    branch = proposal(x,last,cfg['rule']) if phase in (UNKNOWN,DONE) else None
    if branch and .25<clock(x,None)<x['light']['end']-.25:
        t = clock(x,cfg['beta'])
        if .25<t<x['light']['end']-.25:
            w = spread(x,t)
            event = dict(at=m['tick'],t90=t,instant=m['onset']+t,onset=m['onset'],
                         contact=m['contact'],radius=m['radius_px'],branch=branch,
                         interval=w*cfg['temporal']['factor'],spread=w,color=optical)
            reason,phase = branch,DONE
    return dict(at=m['tick'],state=phase,reason=reason,observed=bool(last),color=optical,event=event)


def timeline(seq,cfg):
    prev = None
    for x in seq:
        out = visit(x,prev,cfg)
        yield out
        if out['event']:
            return
        if 'net' in x:
            prev = x


def config():
    path = ROOT/'politica.json'
    expected = (Path(__file__).parent/'congelado41.sha256').read_text().split()[0]
    cfg = json.loads(path.read_text())
    if sha256(path.read_bytes()).hexdigest()!=expected or cfg['hashes']!=hashes():
        raise ValueError('Parámetros distintos de los evaluados')
    if cfg['prior']!=prior_config()['hashes']:
        raise ValueError('Comparador distinto del evaluado')
    return cfg
