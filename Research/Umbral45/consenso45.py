"""45E. Separar propuestas heredadas de la confirmación persistente entre visitas."""
from pausa45 import evidence as clock_inputs,regress
from doble45 import passes,SLOW
from residuo45 import reference,residual
from analizarB45 import complete
import numpy as np
from functools import lru_cache
from banco45 import ROOT


def tint(flag):
    if not flag or any(x is None or not np.isfinite(x) for x in flag.values()):
        return None
    a,b,c = flag['blue'],flag['proximal'],flag['tip']
    # Las dos estimaciones de azul comparten muchos parches. Entre ambas
    # aportan el mismo peso que la proyección bicolor.
    return .25*(a+b)+.5*c


def optical(v,cut):
    d = v['data']
    return (v['score']>=cut and v['t']>5. and v['end']-v['t']>2.
            and d['amp']>.045 and d['rank_rho']>.35 and d['p']>.5 and d['halt']<.50
            and d['loc']<.50 and d['onset']<.16 and d['agree']<2.5
            and d['support']>.65 and d['early']>.2)


def candidate(original,views,flags,cut=.78,max_residual=.09,keep=.70):
    old = original['at'] if original else None
    obs = {v['at']:v for v in views}
    prev = []
    for k in sorted(set(obs)|({old} if original else set())):
        if k==old and original['t90']<=5.:
            return original,None
        v = obs.get(k)
        if v is None:
            continue
        flag = tint(flags.get(str(k)))
        if (k==old and v['score']>keep and v['veto'] and v['data']['amp']>.045
                and flag is not None and -.10<flag<max_residual):
            return original,v
        if not optical(v,cut):
            continue
        for a,ratio in reversed(prev):
            if not (1<=k-a['at']<=7 and abs(v['t']-a['t'])<2.):
                continue
            if ratio is None or flag is None or not passes(v) or not passes(a):
                continue
            if -.10<.5*(flag+ratio)<max_residual and abs(flag-ratio)<.10:
                return dict(at=k,t90=v['t'],branch=SLOW,proposed=a['at']),v
        prev.append((v,flag))
    return None,None


@lru_cache(None)
def model():
    from pathlib import Path
    from hashlib import sha256
    source = ROOT/'consenso.npz'
    digest = Path(__file__).with_name('consenso45.sha256').read_text().split()[0]
    if sha256(source.read_bytes()).hexdigest()!=digest:
        raise ValueError('Los pesos del lector de frontera han cambiado.')
    with np.load(source,allow_pickle=False) as f:
        return dict(f)


def time_event(e,v,views,weights):
    if not v or e['t90']<=5. or abs(v['t']-e['t90'])>2.:
        return e
    delta = regress(clock_inputs(v,views),weights)
    # La fecha y su dispersión no incluyen ningún canal de reposo.
    t = float(np.clip(.15*e['t90']+.85*(v['t']+delta.mean()),
                      max(4.5,e['t90']-3.),min(v['end']-.50,e['t90']+6.)))
    if t<=4.5 or t>=v['end']:
        return e if 'interval' in e else None
    s = max(.60,.045*t,float(delta.std()))
    out = dict(e,t90=t,raw=e['t90'],spread=s,interval=s*float(weights['factor']))
    if 'instant' in out:
        out['instant'] = out['onset']+out['t90']
    return out


def event(original,views,z):
    ref = reference(z)
    flags = {str(v['at']):residual(ref,v['at']) for v in views if v['score']>.5}
    e,v = candidate(original,views,flags)
    if not e:
        return None
    return complete(time_event(e,v,views,model()),z['m'] if z else None)
