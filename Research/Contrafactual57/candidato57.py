"""Lector de una sola toma. Ninguna entrada describe el foco o el T90 del simulador."""
import numpy as np
from candidato56 import (analyze,first,SPACE,EPS,inspect,eligible,decode,read,initial_frame,previous,
                         grid,shot,decide as original,run as run56)
from observacion57 import analyze as pair,predict_pair
from calibrar57 import apply

ARMS = ('56','reloj','vigilancia','57')

def clock(x):
    c = x['cal']
    a = x['base']
    gap = x['clean']['time']-a
    if x['signal'][0]>.50:
        # Dos estimadores del residuo, relativo al reloj antiguo y al punto medio.
        return a+.30*gap+.40*c[0]+.55*c[2],'corrección de luz'
    if c[5]>c[4]:
        return a+.50*gap+.55*c[2]+.30*c[3],'consenso con tejido'
    return a,'sin ajuste'

def incompatible(x):
    a,b = x['clean'],x['raw']
    return x['cal'][9]<.75 and min(a['visible'],b['visible'])<.45

def admit(m,v,x):
    if not eligible(m) or not v.get('check') or len(m['calls'])>1:
        return False
    if m['calls'] and abs(m['calls'][0]['at']-x['at'])>EPS:
        return False
    c,g = x['cal'],v['check']
    a,b,l,r = x['clean'],x['raw'],v['memoria'],v['testigo']
    span = x['at']-m['m']['onset']
    if not 9.8-EPS<=span<=10.+EPS or max(a['q90'],b['q90'])>=span:
        return False
    if g['saturation']>=.015 or min(g['margins'])<=.65 or min(g['confidence'])<=.45:
        return False
    if abs(g['halves'][0]-g['halves'][1])>=.70:
        return False
    return (min(p['amplitude'] for p in (a,b,l,r))>.20 and min(p['visible'] for p in (a,b,l,r))>.53
            and c[9]>.95 and c[5]>.53 and max(a['null'],b['null'])<.05)

def veto(d,at,why):
    steps = list(d['trail'])
    if steps and abs(steps[-1]['at']-at)<EPS:
        steps[-1] = dict(steps[-1],action='abstener',reason=why,expert='vigilancia')
    return None,dict(d,trail=steps,route='veto 57',why=why,mix='vigilancia',veto_at=at)

def decide(m,v,x,arm='57'):
    if arm not in ARMS:
        raise ValueError('Motor desconocido')
    e,d = original(m,v)
    if arm=='56':
        return e,d
    guard = arm in ('vigilancia','57')
    if e and guard and not 0.<e['t90']<=e['at']-e['onset']+EPS:
        return veto(d,e['at'],'fuera del tramo observado')
    if not v or not x or not m['m'] or abs(v['at']-x['at'])>EPS:
        # No hay dos trayectorias comparables. Solo es posible la lectura previa.
        return e,d
    if e:
        if abs(e['at']-x['at'])>EPS or abs(e['onset']-m['m']['onset'])>EPS:
            return e,d
        if guard and incompatible(x):
            return veto(d,e['at'],'recuperación sin corroborar')
        age,label = clock(x)
        if not 0.<age<=e['at']-e['onset'] or label=='sin ajuste':
            return e,d
        steps = list(d['trail'])
        if steps:
            steps[-1] = dict(steps[-1],reason=label,expert=label)
        e = dict(e,base57=e['t90'])
    else:
        if arm!='57' or d['wait'] or not admit(m,v,x):
            return None,d
        z,at = m['m'],x['at']
        label = 'corroboración contrafactual'
        age = .5*(v['memoria']['time']+v['testigo']['time'])
        if not 0.<age<=at-z['onset']-.50:
            return None,d
        mid = grid(z,np.zeros(2))[12].tolist()
        e = dict(onset=z['onset'],contact=z['contact'],radius=z['radius'],branch='contrafactual 57',
                 at=at,centro51=m['anchor'] or mid,centro57=mid)
        steps = [dict(index=0,at=at,action='emitir',reason=label,expert=label)]
        d = dict(d,route='adicional 57',why='cifra',mode='contraste reconstruido')
    span = [x['clean'],x['raw'],v['memoria'],v['testigo']]
    width = max(max(age-p['q10'],p['q90']-age) for p in span)
    spread = max(p['mad'] for p in span)
    return dict(e,t90=age,instant=e['onset']+age,via57=label,spread=spread,interval=width),dict(d,trail=steps,mix=label)

def run(path,arm='57'):
    if arm=='56':
        return run56(path)
    m = first(path,analyze(path,SPACE),SPACE)
    e,d = previous(m)
    if not e and not eligible(m):
        return e,d
    t,im,raw = decode(path)
    z = read(t,im,raw,initial_frame(path)) if len(t) and t[-1]>=7. else None
    v = inspect(m,z,True)
    e,_ = original(m,v)
    sample = shot(z,e) if v else None
    x = None
    if sample:
        at,a,b = sample
        x = predict_pair(*pair([(a,b)]),[at])[0]
        apply([(m,e,v,x)])
    return decide(m,v,x,arm)
