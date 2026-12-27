"""Emitir una sola vez, manteniendo separado el pronóstico condicional."""
from math import isfinite


def timing(e,v,z,y,m):
    if (not e or not m or not v or e['t90']<=5. or e['at']!=v['at'] or
            abs(m['onset']-e['onset'])>.16 or abs(v['t']-e['t90'])>4.5):
        return e
    age = v['at']-e['onset']
    if len(y)<10:
        return e
    t = v['t']+.5*(y[7]+y[8])
    if not 4.5<t<age-.25 or abs(t-e['t90'])>4.:
        return e
    return dict(e,t90=float(t),instant=float(e['onset']+t),
                interval=float(max(e['interval'],2.6*y[9])))


def permitted(v,z,y,m):
    d = v['data']
    return bool(v['at']-m['onset']>8. and v['t']>5. and d['amp']>.045 and d['loc']<=.50
                and d['onset']<.16 and d['support']>.65 and d['rank_rho']>.35
                and d['early']>.20 and d['p']>.42 and d['halt']<.50
                and v['score']>.50 and z[0]>1.0 and z[4]<2.35 and y[3]>.20)

def original_point(e,obs,nn,m):
    if e:
        at = e['at']
        if at in obs and at in nn:
            return timing(e,*obs[at],nn[at],m)
    return e

def proposal(v,z,y,m):
    a = v['at']
    t = .66*(a-m['onset']-z[0])+.19*v['t']+.15*(a-m['onset']-y[0])
    if not 5.<t<a-m['onset']-.35 or not isfinite(t):
        return None
    sd = float(max(z[4],y[1],abs(v['t']-t)*.5,.6))
    return timing(dict(at=a,t90=float(t),instant=float(m['onset']+t),onset=m['onset'],
                radius=m['radius'],contact=m['contact'],branch='cambio de pendiente',
                spread=sd,interval=2.65*sd),v,z,y,m)

def policy(e,vis,nn,m,threshold=.68,guard=0.,legacy=0.,proof=3.35):
    obs = {v['at']:(v,z) for v,z in vis}
    revised = original_point(e,obs,nn,m)
    trail = []
    tried = False
    for at in sorted(set(obs)|({e['at']} if e else set())):
        if e and at==e['at']:
            if e['t90']<=5. or at not in obs or at not in nn:
                return revised
            if obs[at][1][5]<=legacy:
                return revised
        if tried or at not in obs or at not in nn:
            continue
        v,z = obs[at]
        y = nn[at]
        if not permitted(v,z,y,m):
            continue
        last = trail[-1] if trail else None
        trail.append((v,z))
        if not last or at-last[0]['at']>3 or abs((at-z[0])-(last[0]['at']-last[1][0]))>1.5:
            continue
        if v['score']<threshold or z[1]<proof or z[0]>7.:
            continue
        cand = proposal(v,z,y,m)
        if not cand:
            continue
        tried = True
        if not (v['veto'] and last[0]['veto']):
            continue
        if .5*(z[5]+last[1][5])<guard:
            return cand

def prospective(nn,m):
    # La condición se decide enteramente sobre instantes ya vistos.
    prior = None
    for tick,y in sorted(nn.items()):
        age = tick-m['onset']
        ahead = -y[0]
        if (prior and tick-prior[0]==1 and 1.<=ahead<=5. and y[1]<2.4
                and abs(y[6]-prior[1][6])<.90 and y[2]>.105 and y[3]<.38):
            return dict(at=tick,onset=m['onset'],prediction=y[6],lead=ahead,scale=y[1])
        prior = (tick,y)
