"""Motor causal. Las ampliaciones se deciden por separado de la corrección temporal."""
import numpy as np
from candidato55 import analyze,first,SPACE,EPS,decide as previous,timestamp,mode
from banco47 import decode,read,initial_frame
from calibrar56 import infer,features,candidates
from memoria56 import predict_all,weights
from muestras56 import shot,encode
from respaldo56 import prepare,validate,eligible,grid

def calibrate(batch):
    if not batch:
        return
    x = [features(m,e,d,v) for m,e,d,v in batch]
    result = infer(np.stack([f for _,f in x]),weights('ajuste'))
    for (_,_,_,v),(t,_),correction in zip(batch,x,result,strict=True):
        v.update(base=t,bias=correction.tolist())

def permission(m,v):
    if not eligible(m) or not v or not v.get('check'):
        return False
    check = v['check']
    t1,t2 = check['halves']
    if abs(t1-t2)>.25 or min(check['margins'])<.76 or min(check['confidence'])<.50 or check['saturation']>.015:
        return False
    h = m['h']
    a,b = v['memoria'],v['testigo']
    accurate = min(a['hit'],b['hit'])
    visible = min(a['visible'],b['visible'])
    estimate = .67*a['time']+.33*b['time']
    if abs(a['time']-b['time'])>=.65 or max(a['remaining'],b['remaining'])>=.10:
        return False
    if min(a['amplitude'],b['amplitude'])<=.20 or visible<=.60 or h['amplitud']<=4.5:
        return False
    if m['calls']:
        s,p,u = m['selection'][0],m['calls'][0],m['trust'][0]
        if not timestamp(p) or not p['has'] or abs(p['at']-v['at'])>EPS:
            return False
        if abs(s['time']-estimate)>=.8 or min(p['p'],p['veto'])<=.60 or (s['support'] or 0.)<=.20:
            return False
        if h['indice']<=.92 or u['accept']<=.91 or accurate<=.38:
            return False
        estimate = .55*s['time']+.45*estimate
    elif h['indice']<=.96 or accurate<=.41:
        return False
    return max(abs(t1-estimate),abs(t2-estimate))<.8

def decide(m,v,expand=True):
    e,d = previous(m)
    if not v:
        return e,d
    t = .67*v['memoria']['time']+.33*v['testigo']['time']
    steps = list(d['trail'])
    if e:
        if 'index' not in d or abs(e['at']-v['at'])>EPS:
            return e,d
        idx = d['index']
        resume = max(m['calls'][idx]['seq'][1],v['memoria']['resume'],v['testigo']['resume'])
        age = e['t90']+(.31+.58*resume)*(t-e['t90'])+.24*v['bias'][1]
        if not 0.<age<=e['at']-e['onset']:
            return e,d
        label = 'persistencia y fase'
        e = dict(e,base56=e['t90'])
        steps[-1] = dict(steps[-1],reason=label,expert=label)
    else:
        if not expand or d['wait'] or not permission(m,v):
            return None,d
        z = m['m']
        age = .55*v['base']+.45*t if m['calls'] else t
        at = v['at']
        if not 9.8-EPS<=at-z['onset']<=10.+EPS or not .0<age<=at-z['onset']-.50:
            return None,d
        label = 'persistencia en dos grupos'
        mid = grid(z,np.zeros(2))[12].tolist()
        spread = max(v[k]['mad'] for k in ('memoria','testigo'))
        interval = max(max(age-v[k]['q10'],v[k]['q90']-age) for k in ('memoria','testigo'))
        e = dict(onset=z['onset'],contact=z['contact'],radius=z['radius'],branch='persistencia 56',
                 spread=spread,interval=interval,at=at,centro51=m['anchor'] or mid,centro56=mid)
        steps = [dict(index=0,at=at,action='emitir',reason=label,expert=label)]
        d = dict(d,route='adicional 56',why='cifra',mode=mode(m['calls'][0]) if m['calls'] else 'malla de contacto')
    return dict(e,t90=age,instant=e['onset']+age,via56=label),dict(d,trail=steps,mix=label)

def inspect(m,z,expand):
    e,d = previous(m)
    if not e and not (expand and eligible(m)):
        return
    sample = shot(z,e)
    if not sample:
        return
    at,a,b = sample
    v = dict(predict_all(encode(a[None],b[None]))[0],at=at)
    if not e:
        item = prepare(z,at)
        if item:
            v['check'] = validate([item])[0]
    calibrate([(m,e,d,v)])
    return v

def run(path,expand=True):
    m = first(path,analyze(path,SPACE),SPACE)
    e,d = previous(m)
    if not e and not (expand and eligible(m)):
        return e,d
    t,im,raw = decode(path)
    z = read(t,im,raw,initial_frame(path)) if len(t) and t[-1]>=7. else None
    return decide(m,inspect(m,z,expand),expand)
