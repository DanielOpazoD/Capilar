"""Réplica. Conservar cada salida del reloj elegido y comprobar las abstenciones al final."""
from pathlib import Path
import numpy as np
import tempfile
import candidato58 as base
from candidato58 import prev,EPS
from orden53 import conflict
from referencia36 import cut

ARMS = ('57','reloj','58B')

def qualifies(m,d,v,l,x):
    if d['wait'] or 'veto_at' in d or 'veto' in d['why'] or not prev.eligible(m):
        return False
    if not x or not v or not l or 'local' not in x or len(m['calls'])>1:
        return False
    at = x['at']
    if m['calls'] and abs(m['calls'][0]['at']-at)>EPS:
        return False
    if not 9.8-EPS<=at-x['onset']<=10.+EPS or abs(m['m']['onset']-x['onset'])>EPS:
        return False
    pre,c = x['pre'],x['cal']
    if not pre[0] or x['sat']>=.025 or abs(pre[2])>=.09 or abs(pre[3])>=.13:
        return False
    t,s,_ = x['base']
    group = [x['campo'],x['media'],l['raw'],l['clean'],v['memoria'],v['testigo']]
    return (0.<t<5. and abs(t-s)<.65 and min(p['visible'] for p in group)>.30
            and np.ptp([p['time'] for p in group])<1.8 and c[10]>.60 and c[12]>.75
            and min(c[4],x['local'][2])>.40)

def decide(m,v,l,x,arm='58B'):
    if arm not in ARMS:
        raise ValueError('Lector desconocido.')
    e,d = base.decide(m,v,l,x,'57' if arm=='57' else 'reloj')
    if e or arm!='58B' or not qualifies(m,d,v,l,x):
        return e,d
    age = x['base'][0]+.5*(x['cal'][1]+x['local'][0])
    if not 0.<age<5.:
        return None,d
    z = m['m']
    mid = prev.grid(z,np.zeros(2))[12].tolist()
    group = [x['campo'],x['media'],l['raw'],l['clean'],v['memoria'],v['testigo']]
    width = max(max(age-p['q10'],p['q90']-age) for p in group)
    label = 'extinción del gradiente inicial'
    e = dict(at=x['at'],onset=z['onset'],contact=z['contact'],radius=z['radius'],
        branch='contraste 58B',centro51=m['anchor'] or mid,centro58=mid,via58=label,
        t90=age,instant=age+z['onset'],spread=max(p['mad'] for p in group),interval=width)
    steps = [dict(index=0,at=x['at'],action='emitir',reason=label,expert=label)]
    return e,dict(d,route='adicional 58B',trail=steps,mix=label,why='cifra',mode='gradiente de vecindad')

def run(path,arm='58B'):
    if arm!='58B':
        return base.run(path,arm)
    m = prev.first(path,prev.analyze(path,prev.SPACE),prev.SPACE)
    # Conservar la primera observación si la rama antigua entrega una cifra más tarde.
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
            e,d = decide(*base.observe(short,early))
            if e or d['wait']:
                return e,d
    return decide(*base.observe(path,m))
