"""Corrección temporal y ampliación independientes, sin acceso a la verdad programada."""
from pathlib import Path
import tempfile,subprocess
import numpy as np
from candidato54 import (decide as previous,timestamp,mode,moving,BAD,EPS,observe,estimate,attach,
                         chronological,zones,assign)
from orden54 import earliest,conflict,decode
from muestras55 import forecast,NAMES
from registro55 import sample
from calibrar55 import apply

SPACE = ('espacio','onda')
TIME = ('temporal','curva')

def allowed(m,models):
    p,u,h = m['calls'][0],m['trust'][0],m['h']
    if m['e51'] or not timestamp(p) or p['span']>10.+EPS or not p['has']:
        return False
    if h['motivo'] not in ('recuperación ambigua','tiempos discordantes','sensible al reposo','contraste pequeño'):
        return False
    if h.get('indice',0.)<.89 or min(h.get('margen',[1.]))<.80:
        return False
    if min(p['p'],p['veto'])<.68 or u['accept']<.94 or max(u['hit'])<=.30:
        return False
    if mode(p) in BAD or p['cross']<=.42 or p['contrast']<=5. or p['amplitude']<=4.5:
        return False
    if not u['witness'] or moving(u['witness']) or u['phase'][8]<=.55:
        return False
    s = m['selection'][0]
    estimates = m['estimaciones'][0]
    if not estimates or not s['support'] or s['support']<.28 or s['visible']<=.70:
        return False
    a,b = [estimates[k] for k in models]
    return (min(a['visible'],b['visible'])>=.72 and (a['visible']+b['visible'])/2.>=.82
        and (a['hit']+b['hit'])/2.>.35 and (abs(a['time']-s['time'])+abs(b['time']-s['time']))/2.<.75)

def clock(p,u,a,b):
    # El reloj no recibe la referencia previa, los votos de reposo ni la acción.
    resume = min(1.,.30*(p['seq'][1]+u['phase'][4]+u['resume']+a['resume']+b['resume']))
    short = .5*(a['resid'][1]+b['resid'][1])
    long = .5*(a['resid'][2]+b['resid'][2])
    return (1.-resume)*.35*short+resume*long

def decide(m,expand=True,models=SPACE):
    e,d = previous(m)
    if e and 'index' not in d:
        return e,d
    if not e:
        if not expand or not m['calls'] or d['wait'] or not allowed(m,models):
            return None,d
        z,p = m['m'],m['calls'][0]
        e = dict(onset=z['onset'],contact=z['contact'],radius=z['radius'],branch='corroboración 55',
             spread=p['dev_c'],interval=max(.5*p['width'],p['dev_c']),at=p['at'],centro51=m['anchor'])
        d = dict(d,index=0,mode=mode(p),route='adicional 55',why='cifra')
    j = d['index']
    pair = m['estimaciones'][j]
    if not pair:
        return e,d
    p,u = m['calls'][j],m['trust'][j]
    a,b = [pair[k] for k in models]
    shift = clock(p,u,a,b)
    t = m['selection'][j]['time']
    v = min(e['at']-e['onset'],max(.01,t+shift))
    code = 'propagación y fase' if models==SPACE else 'curva y fase'
    label = 'consenso de 54 con ajuste de '+code
    out = dict(e,t90=v,instant=e['onset']+v,base55=t,via55=code)
    steps = [dict(x) for x in d['trail']]
    assert steps[-1]['index']==j and abs(steps[-1]['at']-p['at'])<EPS
    steps[-1].update(action='emitir',reason=label,expert=code)
    return out,dict(d,trail=steps,mix=label)

def analyze(path,models):
    m,b,z = observe(path)
    estimate([m],b)
    attach(m,b,path,z)
    m = chronological(path,m)
    if m['calls']:
        n = len(m['calls'])
        assign([m],b['dense'][:n],np.stack([zones(z,p['at']) for p in m['calls']]))
    m = earliest(path,m)
    forecast([m],[[sample(z,p['at']) for p in m['calls']]],models)
    apply([m],models)
    return m

def first(path,m,models):
    # Antes de heredar una cifra tardía revisar cualquier oportunidad física anterior.
    if not conflict(m) or not timestamp(m['calls'][0]):
        return m
    at = m['calls'][0]['at']
    t = decode(path)[0]
    n = int(np.searchsorted(t,at+EPS,side='right'))
    if not 0<n<len(t):
        raise ValueError('Falta el corte previo')
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)/'primero.mp4'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(path),'-map','0:v:0',
                        '-frames:v',str(n),'-c:v','copy',str(q)],check=True)
        real = decode(q)[0]
        if len(real)!=n or not np.allclose(real,t[:n],rtol=0.,atol=.0001):
            raise ValueError('Corte previo incompatible')
        prior = analyze(q,models)
        if decide(prior,True,models)[0]:
            return prior
    return m

def run(path,expand=True,models=SPACE):
    m = analyze(path,models)
    return decide(first(path,m,models) if expand else m,expand,models)
