"""Aplicación de la política a una visita sin acceder al simulador ni al futuro."""
from pathlib import Path
import tempfile
import numpy as np
from orden53 import conflict
from referencia36 import cut
from candidato59 import decide as earlier,inspect,wants,prev,EPS
from lectura59 import SELECTED as BASE
from historia60 import proxies,eligible
from zonas60 import register
from fusion60 import observe as infer,LABELS
from politica60 import blend,permit

ARMS = ('59','comun','zonas','extra','60','temporal')
def details(obs,w,clocks,f,g,active):
    c,a,info,stats = infer(obs,w,clocks,f,g,active)
    age,weights,risk,hit = blend(c,a)
    authorize = permit(c,a,info,stats,np.asarray(w['post'])[None],g)
    return dict(c=c[0].tolist(),weights=weights[0].tolist(),risk=risk[0].tolist(),
        hit=hit[0].tolist(),age=float(age[0]),authorized=bool(authorize[0]),
        stability=info[0].tolist(),prob=float(a[0,3]),temporal=float(stats[0,-1]),
        sd=float(stats[0,3]),expert=LABELS[weights[0].argmax()])

def compute(z,data,m,v,l,x,w,control=False):
    if not w or 'cal' not in w:
        return
    e,d = earlier(m,v,l,x,w,BASE)
    if not e and not eligible(m,d,w):
        return
    t,_,raw = data() if callable(data) else data
    a = register(t,raw,z,w['at'])
    c,f,g = (np.asarray(k)[None] for k in proxies(m,e,v,l,x,w))
    pack = dict(at=w['at'],onset=w['onset'],local=details(a,w,c,f,g,True))
    if control:
        pack['fixed'] = details(a,w,c,f,g,False)
    return pack

def decide(m,v,l,x,w,pack,arm='60'):
    if arm not in ARMS:
        raise ValueError('Variante desconocida')
    e,d = earlier(m,v,l,x,w,BASE)
    if arm=='59' or not pack or not w or abs(pack['at']-w['at'])>EPS or abs(pack['onset']-w['onset'])>EPS:
        return e,d
    if e and (arm=='extra' or abs(e['at']-w['at'])>EPS or abs(e['onset']-w['onset'])>EPS):
        return e,d
    info = pack['fixed' if arm=='comun' else 'local']
    age = info['c'][-2] if arm=='temporal' else info['age']
    if not 0.<age<=min(10.,w['at']-w['onset']):
        return e,d
    if e:
        e = dict(e,base60=e['t90'])
        reason = 'mezcla de relojes' if arm!='temporal' else 'mediana temporal'
        steps = list(d['trail'])
        if steps:
            steps[-1] = dict(steps[-1],reason=reason,expert=info['expert'])
        width = e['interval']+abs(age-e['t90'])
    else:
        if arm not in ('extra','60') or not eligible(m,d,w) or not info['authorized']:
            return None,d
        z = m['m']
        mid = prev.grid(z,np.zeros(2))[12].tolist()
        e = dict(onset=z['onset'],contact=z['contact'],radius=z['radius'],branch='trayectorias 60',
                 at=w['at'],centro51=m['anchor'] or mid,centro60=mid)
        reason = 'confirmación por zonas'
        steps = [dict(index=0,at=w['at'],action='emitir',reason=reason,expert=info['expert'])]
        d = dict(d,route='adicional 60',why='cifra',mode='trayectorias del pulpejo')
        width = max([max(age-a['q10'],a['q90']-age) for a in
                      (x['campo'],x['media'],l['clean'],l['raw'],v['memoria'],v['testigo'])])
    e.update(t90=age,instant=e['onset']+age,via60=reason,experto60=info['expert'],
             spread=max(e.get('spread',0.),info['sd']),interval=max(width,info['sd']))
    return e,dict(d,trail=steps,mix=reason)

def observe(path,m,control=False):
    data = None
    z = None
    if wants(m):
        data = prev.decode(path)
        t,im,raw = data
        z = prev.read(t,im,raw,prev.initial_frame(path)) if len(t) and t[-1]>=7. else None
    args = inspect(m,z)
    return *args,compute(z,data,*args,control=control)

def visit(path,arm='60',control=False):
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
            first = observe(short,early,control)
            e,d = decide(*first,arm)
            if e or d['wait']:
                return first
    return observe(path,m,control)

def run(path,arm='60'):
    return decide(*visit(path,arm,arm=='comun'),arm)
