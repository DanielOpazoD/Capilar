"""Regla causal experimental. Se mantiene la primera cifra y se puede responder indeterminado."""
from hashlib import sha256
from math import isfinite
from pathlib import Path
import json
import numpy as np
from banco43 import ROOT
from red43 import digests
from politica41 import aligned,visit,clock,spread,UNKNOWN,ACTIVE,DONE,STALLED,EMPTY,LABELS,times
from salvaguarda41 import config as reference
from contraste42 import conflict
from reloj43 import predictors
from incremento43 import digest
from anclas43 import track


def config():
    path = ROOT/'regla.json'
    expected = (Path(__file__).parent/'congelado43.sha256').read_text().split()[0]
    if sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError('Cambió la regla de lectura')
    cfg = json.loads(path.read_text())
    if cfg['prior']!=reference('41C') or cfg['weights']!=digests() or cfg['change']!=digest():
        raise ValueError('Cambió el lector de base o la red de nivel')
    return cfg


def valid(x):
    if 'net' not in x or not x.get('signal'):
        return False
    for name in ('net','signal','color','light','other','phys','q'):
        if not all(v is None or isfinite(v) for v in (x.get(name) or {}).values()):
            return False
    return True


def check(x,a,history):
    if not a or not valid(a) or not valid(x):
        return None
    return track(x,history)


def extra(x,a,t,h):
    # La rama adicional requiere un cambio de al menos cinco puntos observado
    # entre ventanas del mismo pulpejo. La duración solo puede limitar su uso.
    s,n,c,p,q,v = (x[k] for k in ('signal','net','color','light','q','other'))
    b = a['signal']
    e = p['exc']
    return (h['peak']>.05 and h['debt']<.10 and p['end']-t<7. and
            e>.05 and p['support']>.80 and q['glareBody']<.08 and q['glare']<.09 and
            q['witness']>2.5 and q['signal']>3.5 and x['rest'] is not None and
            abs(x['rest'])<.085*e and abs(c['gap'])<.085*e and c['optical_sd']<.12*e and
            c['absent']<.10 and s['t90'] and s['support']>=6 and s['early']>.32 and
            s['conf']>.55 and s['rebound']<.10 and s['late']<.075 and s['absence']<.15 and
            s['passage']>.86 and b['passage']>.60 and n['done']>.78 and c['done']>.82 and
            a['net']['done']>.52 and a['color']['done']>.50 and c['low']>.73 and
            max(c['debt'],n['debt'])<.06 and abs(c['t']-n['tt'])<1.9 and
            abs(c['t']-times(x)[0])<2.4 and v['phase_std']<.90 and n['width']<2. and n['sd']<1.6)


def decision(x,history,cfg,mode):
    base = cfg['prior']
    prev = history[-1] if history else None
    out = visit(x,prev,base)
    if out['state'] not in (UNKNOWN,DONE):
        return out
    a = prev if aligned(prev,x) else None
    h = check(x,a,history)
    rejected = dict(out,state=UNKNOWN,event=None,reason='falta confirmar el cambio de color')
    if mode=='43V':
        return rejected if out['state']==DONE and (not h or h['debt']>=.10) else out
    if not h or conflict(x):
        return rejected if out['state']==DONE else out
    s = x['signal']
    doubt = h['debt']>=.10 and s['late']>=.075
    if doubt or s['absence']>.20 or s['early']<.20:
        return rejected if out['state']==DONE else out
    if not x.get('other'):
        return out
    if out['state']==DONE and (s['passage']<.60 or h['debt']>=.10) and not out['event']:
        out = rejected
    m = x['m']
    original = bool(out['event'])
    t = clock(x,base['beta']) if x['light']['exc']>.04 else 0.
    end = x['light']['end']
    if not .25<t<end-.25:
        return out
    if not original:
        if mode=='43P' and 'placebo' in x:
            h = track(dict(x,inc=x['placebo']),history)
        if not h or not extra(x,a,t,h):
            return out
    _,z = predictors(x,base['beta'])
    delta = float(np.clip(z@cfg['beta'],-1.5,1.5))
    revised = t+delta
    if .25<revised<end-.25:
        t = revised
    w = spread(x,t)
    branch = 'confirmación óptica' if original else 'doble evidencia óptica'
    event = dict(at=m['tick'],t90=t,instant=m['onset']+t,onset=m['onset'],contact=m['contact'],
                 radius=m['radius_px'],branch=branch,interval=w*cfg['temporal']['factor'],spread=w,
                 color=out['color'],level=x['signal']['d'],cross=x['signal']['t90'],motion=h)
    return dict(out,state=DONE,reason=branch,event=event)


def timeline(seq,cfg,mode='43'):
    if mode not in ('43','43V','43P'):
        raise ValueError('Modo desconocido')
    history = []
    for x in seq:
        out = decision(x,history,cfg,mode)
        yield out
        if out['event']:
            return
        if 'net' in x:
            history.append(x)
