"""Separar la selección del tiempo del permiso de emisión. El segundo se evalúa por separado."""
import numpy as np
from candidato53 import decide as previous,estimate,attach,observe,moving,mode,BAD,timestamp
from orden53 import chronological
from senal52 import EPS
from campo54 import zones
from rasgos54 import features,BASE
from elegir54 import choices

def assign(ms,dense,anatomy):
    d = features(ms,dense)
    decisions = choices(d,anatomy)
    j = 0
    for m in ms:
        n = len(m['calls'])
        m['selection'] = decisions[j:j+n]
        j += n
    assert j==len(decisions)

def can_add(m,k):
    p,u,h = m['calls'][k],m['trust'][k],m['h']
    if k!=0 or m['e51'] or not timestamp(p) or p['span']>10.+EPS or not p['has']:
        return False
    if h['motivo'] not in ('recuperación ambigua','tiempos discordantes','sensible al reposo','contraste pequeño'):
        return False
    if h.get('indice',0.)<.90 or min(h.get('margen',[1.]))<.85:
        return False
    if min(p['p'],p['veto'])<.77 or u['accept']<.965:
        return False
    if mode(p) in BAD or p['cross']<.48 or p['contrast']<5.5 or p['amplitude']<5.:
        return False
    if not u['witness'] or moving(u['witness']) or u['phase'][8]<=.55 or max(u['hit'])<.32:
        return False
    support = m['selection'][k]['support']
    return support is not None and support>=.48

def decide(m,expand=True):
    e,d = previous(m)
    if e and 'index' not in d:
        return e,d
    if not e:
        if not expand or not m['calls'] or d['wait'] or not can_add(m,0):
            return None,d
        z,p = m['m'],m['calls'][0]
        e = dict(onset=z['onset'],contact=z['contact'],radius=z['radius'],branch='selección 54',
             spread=p['dev_c'],interval=max(.5*p['width'],p['dev_c']),at=p['at'],centro51=m['anchor'])
        d = dict(d,index=0,mode=mode(p),route='adicional 54',why='cifra')
    j = d['index']
    a = m['selection'][j]
    span = e['at']-e['onset']
    if not 0.<span<=10.+EPS:
        raise ValueError('La decisión excede el plazo.')
    v = min(span,max(.01,a['time']))
    out = dict(e,t90=v,instant=e['onset']+v,via54=a['winner'])
    trail = [dict(step) for step in d['trail']]
    assert trail and trail[-1]['index']==j
    trail[-1].update(action='emitir',reason=a['label'],expert=a['winner'])
    return out,dict(d,trail=trail,mix=a['label'])

def analyze(path):
    m,b,z = observe(path)
    estimate([m],b)
    attach(m,b,path,z)
    m = chronological(path,m)
    n = len(m['calls'])
    if n:
        anatomy = np.stack([zones(z,p['at']) for p in m['calls']])
        assign([m],b['dense'][:n],anatomy)
    return m

def run(path):
    return decide(analyze(path))
