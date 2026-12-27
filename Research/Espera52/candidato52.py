"""Relojes por estado visible. Las decisiones reciben mediciones, nunca metadatos de la escena."""
from statistics import median
from senal52 import capture,EPS
from modelos52 import LABELS

def clip(x,a,b):
    return max(a,min(x,b))

def mode(p):
    # La red capta la pausa breve. El bosque exige forma, cromaticidad y coherencia espacial.
    v = [.72*x+.28*y for x,y in zip(p['seq'],p['state'],strict=True)]
    if max(v[2:])>=.46:
        return LABELS[max(range(2,5),key=v.__getitem__)]
    if v[1]>=.27 and (p['state'][1]>=.085 or p['seq'][1]>=.5):
        return 'reanuda'
    if v[0]<.54 or v[1]>=.14:
        return 'incierta'
    return 'continua'

def request(p,base):
    # Sin acceso a una segunda lectura, incluida su disponibilidad.
    if p['span']>=9.8-EPS:
        return None
    if p['has'] and (p['veto']<.60 or p['p']<.50):
        return 'reposo frágil'
    if p['seq'][1]>=.13 or p['state'][1]>=.18:
        return 'posible pausa'
    if mode(p) in ('sin cierre','activa','artefacto'):
        return 'fase incierta'
    if p['age']-base>.52:
        return 'relojes discordantes'
    return None

def can_open(p,h):
    if p['span']<9.8-EPS or p['span']>10.+EPS or not p['has']:
        return 'falta plazo o reposo'
    if h['motivo'] not in ('recuperación ambigua','tiempos discordantes','sensible al reposo'):
        return 'sin apoyo previo'
    if h.get('indice',0.)<.94 or min(h.get('margen',[1.]))<.92:
        return 'comprobación anterior'
    if p['veto']<.87 or p['p']<.85:
        return 'veto de reposo'
    if p['contrast']<7. or p['amplitude']<6. or p['sd']>=1.5 or p['width']>3.50:
        return 'señal insuficiente'
    if mode(p) in ('sin cierre','activa','artefacto') or p['cross']<.54:
        return 'fase no confirmada'
    if abs(p['clock']-p['net'])>1.25 or abs(p['age']-p['net'])>1.:
        return 'desacuerdo entre familias'
    return None

def estimate(p,base):
    """En segundos desde la retirada. El reposo se excluye incluso al decidir los pesos."""
    c = median([p['continuous'],p['net'],base])
    stable = .45*base+.25*c+.30*p['age']
    kind = mode(p)
    if kind=='reanuda':
        w = .42 if abs(p['resume']-p['age'])<1.20 else .20
        return (1.-w)*p['age']+w*p['resume'],'pausa + red'
    if p['seq'][1]>=.12:
        return .65*p['age']+.35*stable,'red + consenso'
    return stable,'continuo + red + previo'

def decide(meta,wait=True,expand=True):
    e,m = meta['e51'],meta['m']
    reads = meta['calls']
    diag = dict(wait=None,mode='sin mapa',route='51',why=meta['reason'])
    if not reads:
        return e,diag
    a = reads[0]
    diag.update(mode=mode(a),first=mode(a),start=a['at'])
    if e:
        if abs(e['at']-a['at'])>EPS or abs(m['onset']-e['onset'])>.10:
            return e,dict(diag,why='otra referencia')
        base = e['t90']
        why = request(a,base) if wait else None
        p = a
        if why:
            diag.update(wait=why,route='espera')
            if len(reads)<2:
                return None,dict(diag,why='esperar o repetir')
            p = reads[1]
            diag.update(mode=mode(p),second=p['at'])
            if p['has'] and max(p['veto'],p['p'])<.40:
                return None,dict(diag,why='sin confirmación tras esperar')
        if mode(p) in ('activa','artefacto','sin cierre'):
            return None,dict(diag,why='estado incompatible con el cierre',route='abstención')
        route = 'aplazada' if why else 'directa'
    else:
        reason = can_open(a,meta['h']) if expand else 'sin ampliación'
        if reason:
            return None,dict(diag,route='abstención',why=reason)
        p = a
        base = .5*(p['clock']+p['net'])
        route = 'adicional'
        e = dict(onset=m['onset'],contact=m['contact'],radius=m['radius'],branch='espera 52',
                 spread=p['dev_c'],interval=max(.5*p['width'],p['dev_c']))
    budget = p['at']-e['onset']
    if budget<=0. or budget>10.+EPS or p['span']>10.+EPS:
        return None,dict(diag,why='fuera de plazo',route='abstención')
    t,mix = estimate(p,base)
    value = clip(t,.01,budget)
    event = dict(e,t90=value,instant=e['onset']+value,at=p['at'],via52=route,centro51=meta['anchor'])
    return event,dict(diag,route=route,mix=mix,why='cifra',base=base)

def analyze(path):
    from base51 import open_video
    from datos52 import prior_inputs,blocks,old,group
    from explorar52 import attach,sense
    z,(e,h) = open_video(path)
    d,reason = capture(path,z,e)
    meta = dict(e=e,h=h,m=z['m'] if z else None,reason=reason)
    obs,anchor = prior_inputs(meta,d)
    b = group(obs) if obs else None
    previous = blocks(b) if obs else []
    meta.update(anchor=anchor,probes=previous,ix=list(range(len(obs))),
         e51=old(meta,previous[0] if previous else None,anchor))
    attach([dict(reader=meta)],sense(b))
    return meta

def run(path):
    return decide(analyze(path))
