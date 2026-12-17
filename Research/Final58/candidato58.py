"""Decisión causal en la visita de 57. Las cifras extra se reservan para el control final."""
import numpy as np
import candidato57 as prev
from orden57 import earlier
from muestras58 import extract
from ver58 import perceive
from ajustar58 import apply,can
from candidato55 import EPS
from entorno_cruce58 import add
from campo58 import sequence

ARMS = ('57','reloj','vigilancia','58')

def clock(light,x):
    p = x['base'][0]
    delta = .5*(x['cal'][1]+x['local'][0])
    if light['signal'][0]>.50:
        return p+delta,'gradiente con reflejo'
    if abs(x['local'][0])>.10:
        return p+delta,'desfase del campo'
    return p,None

def additional(m,v,l,x):
    if not prev.eligible(m) or not v.get('check') or len(m['calls'])>1:
        return False
    at = x['at']
    if (m['calls'] and abs(m['calls'][0]['at']-at)>EPS) or not 9.8-EPS<=at-x['onset']<=10.+EPS:
        return False
    c = x['cal']
    a = x['campo']
    if not x['pre'][0] or x['sat']>=.025 or min(v['check']['margins'])<=.58:
        return False
    # El indicador de cruce y la precisión esperada son preguntas distintas.
    support = [a,x['media'],v['memoria'],v['testigo'],l['clean'],l['raw']]
    low = min(s['visible'] for s in support)
    if low<=.35 or a['initial']-a['remaining']<=.20:
        return False
    precise = (c[4]>.56 and x['local'][2]>.60 and c[10]>.82 and c[12]>.85 and abs(x['pre'][2])<.085)
    fast = (len(m['calls'])==1 and x['base'][0]<5. and l['signal'][0]<.50 and low>.45
            and c[4]>.40 and l['cal'][9]>.95 and c[10]>.90 and c[12]>.92)
    return precise or fast

def decide(m,v,l,x,arm='58'):
    if arm not in ARMS:
        raise ValueError('Motor desconocido')
    e,d = prev.decide(m,v,l)
    if arm=='57' or not x or not x.get('cal') or not v or not l or not m['m']:
        return e,d
    at = x['at']
    if any(abs(t-at)>EPS for t in (v['at'],l['at'])) or abs(x['onset']-m['m']['onset'])>EPS:
        return e,d
    c = x['cal']
    if e:
        if abs(e['at']-at)>EPS or abs(e['onset']-x['onset'])>EPS:
            return e,d
        if arm!='reloj' and x['pre'][0] and c[10]<.42:
            _,veto = prev.veto(d,at,'huella final incompatible')
            return None,dict(veto,route='veto 58')
        age,label = clock(l,x)
        if label is None or not 0.<age<=at-e['onset']:
            return e,d
        steps = list(d['trail'])
        if steps:
            steps[-1] = dict(steps[-1],reason=label,expert=label)
        e = dict(e,base58=e['t90'])
    else:
        if arm!='58' or d['wait'] or 'veto_at' in d or not additional(m,v,l,x):
            return None,d
        z = m['m']
        label = 'convergencia del campo'
        age = x['base'][0]+.5*(c[1]+x['local'][0])
        if not 0.<age<=at-x['onset']-.50:
            return None,d
        center = prev.grid(z,np.zeros(2))[12].tolist()
        e = dict(onset=z['onset'],contact=z['contact'],radius=z['radius'],branch='evolución 58',
                 at=at,centro51=m['anchor'] or center,centro58=center)
        steps = [dict(index=0,at=at,action='emitir',reason=label,expert=label)]
        d = dict(d,route='adicional 58',why='cifra',mode='gradientes del pulpejo')
    voters = [x['campo'],x['media'],l['raw'],l['clean'],v['memoria'],v['testigo']]
    width = max(max(age-p['q10'],p['q90']-age) for p in voters)
    spread = max(p['mad'] for p in voters)
    return dict(e,t90=age,instant=e['onset']+age,via58=label,spread=spread,interval=width),dict(d,trail=steps,mix=label)

def observe(path,m):
    e,d = prev.previous(m)
    if not e and not prev.eligible(m):
        return m,None,None,None
    t,im,raw = prev.decode(path)
    z = prev.read(t,im,raw,prev.initial_frame(path)) if len(t) and t[-1]>=7. else None
    return inspect(m,z)

def inspect(m,z):
    v = prev.inspect(m,z,True)
    e,_ = prev.original(m,v)
    sample = prev.shot(z,e) if v else None
    if not sample:
        return m,v,None,None
    at,a,b = sample
    l = prev.predict_pair(*prev.pair([(a,b)]),[at])[0]
    prev.apply([(m,e,v,l)])
    e,_ = prev.decide(m,v,l)
    f = extract(z,e)
    seq = sequence(f[0][None],f[1][None]) if f else None
    x = perceive(*(a[None] for a in f),seq=seq)[0] if f else None
    if can(dict(reader=m,obs56=v,obs57=l,x=x,predictions={'57':dict(value=e)})):
        apply([(m,e,v,l,x)])
        add([(m,e,v,l,x)],seq)
    return m,v,l,x

def run(path,arm='58'):
    m = prev.first(path,prev.analyze(path,prev.SPACE),prev.SPACE)
    before = earlier(path,m)
    if before:
        e,d = prev.decide(*before)
        if e or d['wait'] or (before[1] and prev.eligible(before[0])):
            # Repetir el corte también para la nueva ampliación si es posible.
            from referencia36 import cut
            from pathlib import Path
            import tempfile
            with tempfile.TemporaryDirectory() as folder:
                short = Path(folder)/'inicio.mp4'
                cut(path,short,int(np.searchsorted(prev.decode(path)[0],m['calls'][0]['at']+EPS,'right')))
                visit = observe(short,before[0])
                result = decide(*visit,arm)
                if e or d['wait'] or result[0]:
                    return result
    return decide(*observe(path,m),arm)
