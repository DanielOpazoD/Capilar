"""45D. Dos visitas del mismo sitio y comprobación independiente de la huella inicial."""
from functools import lru_cache
import json
from banco45 import ROOT
from pausa45 import correct,read_model
from politica45 import SLOW
from residuo45 import reference,veto
from analizarB45 import complete


def evidence(v):
    d = v['data']
    return (v['score']>=.82 and v['t']>5. and v['end']-v['t']>2.
            and d['amp']>.045 and d['rank_rho']>.35 and d['p']>.50 and d['halt']<.50
            and d['loc']<.50 and d['onset']<.16 and d['agree']<2.5
            and d['support']>.65 and d['early']>.20)


def passes(v):
    g,f,d = v['guard'],v['veto'],v['data']
    return bool(f and g and g['upper']<.10 and -.18*d['amp']<f['field']<.125*d['amp']
                and f['core']<.22*d['amp'])


def candidate(original,views,z):
    prev = []
    old = original['at'] if original else None
    by_tick = {v['at']:v for v in views}
    ref = reference(z)
    for k in sorted(set(by_tick)|({old} if original else set())):
        if k==old and original['t90']<=5.:
            return original,None
        v = by_tick.get(k)
        if not v:
            continue
        early = (k==old and v['score']>.62 and v['veto'] and v['data']['amp']>.045)
        slow = evidence(v)
        if not (early or slow):
            continue
        if veto(ref,k):
            continue
        if early:
            return original,v
        if not passes(v):
            continue
        # Confirmar con dos visitas sin convertir la pausa en un incremento.
        for before in reversed(prev):
            if 1<=k-before['at']<=7 and abs(before['t']-v['t'])<2.:
                return dict(at=k,t90=v['t'],branch=SLOW,proposed=before['at']),v
        prev.append(v)
    return None,None


def decide(original,views,z,factor):
    e,v = candidate(original,views,z)
    if not e or v is None:
        return e
    out = correct(e,v,views,read_model())
    if 'raw' in out:
        out['interval'] = factor*out['spread']
        if 'instant' in out:
            out['instant'] = out['onset']+out['t90']
    return complete(out,z['m'] if z else None)


@lru_cache(None)
def scale():
    return json.loads((ROOT/'doble.json').read_text())['factor']
