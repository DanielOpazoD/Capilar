"""Reloj corregido por la persistencia. La ampliación necesita dos comprobaciones espaciales."""
from pathlib import Path
import tempfile
import numpy as np
from orden53 import conflict
from referencia36 import cut
from candidato58b import decide as before
import candidato58 as base
from candidato58 import prev,EPS
from candidato56 import calibrate,encode,predict_all
from ajustar59 import apply,aligned
from medir59 import measure

ARMS = ('58B','reloj','ampliacion','59')

def candidate(m,d):
    return (m['m'] and m['reason'] in ('mapa','huella inestable') and
            len(m['calls'])<=1 and not d['wait'] and 'veto_at' not in d and 'veto' not in d['why'])

def wants(m):
    e,d = prev.previous(m)
    return e or prev.eligible(m) or candidate(m,d)

def extended(m,z):
    # Observar también mapas ambiguos que no llegaron al filtro de la versión 56.
    # Esta observación nunca concede permiso a un lector anterior.
    f = base.extract(z,None)
    if not f:
        return m,None,None,None
    a,b,r,u = f
    at = float(u[1])
    if m['calls'] and abs(m['calls'][0]['at']-at)>EPS:
        return m,None,None,None
    e,d = prev.previous(m)
    assert not e and not prev.eligible(m)
    v = dict(predict_all(encode(a[None],b[None]))[0],at=at)
    calibrate([(m,None,d,v)])
    l = prev.predict_pair(*prev.pair([(a,b)]),[at])[0]
    prev.apply([(m,None,v,l)])
    seq = base.sequence(a[None],b[None])
    x = base.perceive(*(p[None] for p in f),seq=seq)[0]
    if abs(m['m']['onset']-u[0])<EPS:
        base.apply([(m,None,v,l,x)])
        base.add([(m,None,v,l,x)],seq)
    assert not before(m,v,l,x)[0]
    return m,v,l,x

def inspect(m,z):
    if not z or not wants(m):
        return m,None,None,None,None
    if prev.previous(m)[0] or prev.eligible(m):
        _,v,l,x = base.inspect(m,z)
    else:
        _,v,l,x = extended(m,z)
    e,d = before(m,v,l,x)
    f = base.extract(z,e) if x else None
    w = measure(*(a[None] for a in f))[0] if f else None
    if w:
        apply(m,e,v,l,x,w)
        w.pop('trail')
    return m,v,l,x,w

def clock(w):
    a,b = w['cal'][:2]
    return w['t']+(.8*a+.55*b if abs(a)>.09 else .35*a)

def enough(m,d,w):
    if not candidate(m,d):
        return False
    if m['calls'] and abs(m['calls'][0]['at']-w['at'])>EPS:
        return False
    if not 9.8-EPS<=w['at']-w['onset']<=10.+EPS:
        return False
    lo,gap,tilt,sat,_,_,pr = w['limits']
    p,c,b = w['pre'],w['cal'],w['post']
    # Veto sobre la proyección absoluta en ambas rejillas. Los dos relojes
    # han de coincidir antes de comprobar el nivel de reposo.
    if not p[0] or sat>=.025 or abs(p[2])>=.13 or abs(p[3])>=.15:
        return False
    if min(p[7],p[13])<2. or max(abs(p[9]),abs(p[15]))>=.12 or abs(p[9]-p[15])>=.09:
        return False
    return (0.<w['t']<5. and abs(b[0]-w['t'])<1.25 and lo>.34 and gap<2.4 and
            c[3]>.40 and c[9]>.87 and pr>.32 and b[2]>.60 and b[3]<.10 and
            max(b[13],b[18],b[23],b[28])<.065 and b[6]>.20)

def decide(m,v,l,x,w,arm='59'):
    if arm not in ARMS:
        raise ValueError('Motor desconocido.')
    e,d = before(m,v,l,x)
    if arm=='58B' or not aligned(m,e,v,l,x,w) or 'cal' not in w:
        return e,d
    age = clock(w)
    if not 0.<age<=w['at']-w['onset']:
        return e,d
    if e:
        if arm=='ampliacion':
            return e,d
        label = 'persistencia de la huella'
        steps = list(d['trail'])
        if steps:
            steps[-1] = dict(steps[-1],reason=label,expert=label)
        e = dict(e,base59=e['t90'])
    else:
        if arm=='reloj' or age>=5. or not enough(m,d,w):
            return None,d
        z = m['m']
        mid = prev.grid(z,np.zeros(2))[12].tolist()
        label = 'dos mallas compatibles'
        e = dict(onset=z['onset'],contact=z['contact'],radius=z['radius'],branch='huella 59',
              at=w['at'],centro51=m['anchor'] or mid,centro59=mid)
        steps = [dict(index=0,at=w['at'],action='emitir',reason=label,expert=label)]
        d = dict(d,route='adicional 59',why='cifra',mode='persistencia en el pulpejo')
    group = [x['campo'],x['media'],l['raw'],l['clean'],v['memoria'],v['testigo']]
    width = max(max(age-p['q10'],p['q90']-age) for p in group)
    e = dict(e,t90=age,instant=e['onset']+age,via59=label,pendiente59=w['post'][13],
          spread=max(p['mad'] for p in group),interval=width)
    return e,dict(d,trail=steps,mix=label)

def observe(path,m):
    if not wants(m):
        return m,None,None,None,None
    t,im,raw = prev.decode(path)
    return inspect(m,prev.read(t,im,raw,prev.initial_frame(path)) if len(t) and t[-1]>=7. else None)

def run(path,arm='59'):
    m = prev.first(path,prev.analyze(path,prev.SPACE),prev.SPACE)
    if conflict(m):
        t = prev.decode(path)[0]
        n = int(np.searchsorted(t,m['calls'][0]['at']+EPS,'right'))
        with tempfile.TemporaryDirectory() as folder:
            short = Path(folder)/'inicio.mp4'
            cut(path,short,n)
            times = prev.decode(short)[0]
            if not 0<n<len(t) or len(times)!=n or not np.allclose(times,t[:n],rtol=0.,atol=.0001):
                raise ValueError('No se pudo verificar la visita previa')
            early = prev.first(short,prev.analyze(short,prev.SPACE),prev.SPACE)
            e,d = decide(*observe(short,early),arm)
            if e or d['wait']:
                return e,d
    return decide(*observe(path,m),arm)
