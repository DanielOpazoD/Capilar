"""Política de prefijo. Cada decisión es irreversible y desconoce la duración restante."""
from candidato52 import decide as prior,mode,clip
from observar53 import observe,legacy,timestamp
from senal52 import EPS
from confianza53 import NAMES,extract,scores,load
from consejo53 import choose,context,posterior,load as council
from fase53 import predict
from testigo53 import attach

CLOCKS = NAMES+('fase',)
BAD = ('activa','artefacto','sin cierre')

def estimate(metas,b):
    for m in metas:
        m['trust'] = []
    if b is None:
        return
    vec = predict(b)
    d = extract(metas,b)
    out = scores(d,load())
    cdf = posterior(context(d,vec),council())
    for m in metas:
        for i in m['ix']:
            u = {k:x[i].tolist() for k,x in out.items()}
            ph = vec[i].tolist()
            m['trust'].append(dict(u,phase=ph,council=choose(u['t'],ph,cdf[i])))

def clock(p,u):
    """El color previo no participa en la elección de segundos."""
    c = u['council']
    ph = u['phase']
    v = u['t'][0]
    strength = max(ph[4],u['resume'],p['seq'][1])
    # Si pesa la reanudación, un tramo largo plano puede arrastrar al primer consenso.
    if strength>=.30 or (strength>=.15 and u['gap']>0.):
        return .63*ph[0]+.27*c['blend']+.10*v,'fase y consenso'
    if c['advantage']>=.12:
        return .70*c['blend']+.30*c['median'],'consenso corregido'
    if strength>=.15 or u['gap']>0.:
        return .43*ph[0]+.40*c['blend']+.17*v,'fase y continuidad'
    return .50*c['blend']+.36*v+.14*ph[0],'continuidad y consenso'

def moving(w):
    # Componente cromática concordante frente al brillo y al ruido cuadro a cuadro.
    if not w:
        return False
    return w['recent']['votes']>=3 or (w['final']['votes']>=3 and w['earlier']['votes']>=3)

def admissible(p,u,h):
    if not timestamp(p) or not p['has'] or h['motivo'] not in (
            'recuperación ambigua','tiempos discordantes','sensible al reposo'):
        return False
    if h.get('indice',0.)<.92 or min(h.get('margen',[1.]))<.92:
        return False
    if min(p['p'],p['veto'])<.81 or u['accept']<.97 or max(u['hit'])<.40:
        return False
    if mode(p) in BAD or p['cross']<.54 or p['contrast']<6. or p['amplitude']<5.:
        return False
    return bool(u['witness'] and not moving(u['witness']) and u['phase'][8]>.55
        and abs(p['age']-p['net'])<.90 and abs(p['age']-u['phase'][0])<1.20)

def interim(a,p,u,reason):
    w = u['witness']
    if not u['fresh'] or not w or not p['has'] or not a['has'] or mode(p) in BAD:
        return 'falta confirmación independiente'
    if moving(w):
        return 'todavía cambia el color'
    if min(p['p'],p['veto'])<.81 or u['accept']<.97 or p['cross']<.55:
        return 'apoyo insuficiente'
    if reason=='reposo frágil':
        if w['since']['votes']<3 or w['since']['snr']<3. or u['gap']<1.4:
            return 'no se confirma la reanudación'
    elif min(a['p'],a['veto'])<.70:
        return 'primera lectura débil'
    if u['confidence']<.50 or u['worth']>=.10 or u['change']>.045 or max(u['hit'])<.44:
        return 'conviene observar otra vez'
    if abs(u['phase'][0]-u['t'][0])>.95 or u['phase'][8]<.65:
        return 'desacuerdo temporal'
    return None

def decide(m,adaptive=True,expand=True):
    calls = m['calls']
    a = calls[0] if calls else None
    first,d = prior(legacy(m,calls[:1]))
    why = d['wait']
    trail = []
    diag = dict(d,trail=trail)
    if not calls or d['route']=='51':
        return first,diag
    def step(k,action,reason):
        p,u = calls[k],m['trust'][k]
        trail.append(dict(at=p['at'],index=k,action=action,reason=reason,
                     expert=CLOCKS[u['council']['first']]))
    def emit(k,e,route):
        p,u = calls[k],m['trust'][k]
        t,mix = clock(p,u)
        span = p['at']-e['onset']
        if not 0.<span<=10.+EPS or p['span']>10.+EPS:
            return None,dict(diag,route='abstención',why='fuera de plazo')
        v = clip(t,.01,span)
        result = dict(e,t90=v,instant=e['onset']+v,at=p['at'],via53=route,centro51=m['anchor'])
        step(k,'emitir',mix)
        return result,dict(diag,route=route,mode=mode(p),mix=mix,why='cifra',index=k)
    u = m['trust'][0]
    if not m['e51']:
        if first:
            return emit(0,first,'adicional 52')
        if expand and admissible(a,u,m['h']):
            z = m['m']
            base = dict(onset=z['onset'],contact=z['contact'],radius=z['radius'],branch='consenso 53',
                  spread=a['dev_c'],interval=max(.5*a['width'],a['dev_c']))
            return emit(0,base,'adicional 53')
        step(0,'abstenerse',d['why'])
        return None,diag
    if first and adaptive and not timestamp(a) and (u['change']>=.11 or u['worth']>=.16):
        why = 'posible mejora al esperar'
        diag.update(wait=why,route='espera')
    if not why:
        if first:
            return emit(0,first,'directa')
        step(0,'abstenerse',d['why'])
        return None,diag
    step(0,'esperar',why)
    for k in range(1,len(calls)):
        p,u = calls[k],m['trust'][k]
        if not timestamp(p):
            if adaptive:
                reason = interim(a,p,u,why)
                if not reason:
                    return emit(k,m['e51'],'intermedia')
                step(k,'esperar',reason)
            continue
        # La última comprobación conserva los requisitos originales y añade evidencia de adquisición.
        e,end = prior(legacy(m,calls[:k+1]))
        if not adaptive:
            return emit(k,e,'aplazada') if e else (None,end)
        weak = p['has'] and max(p['veto'],p['p'])<.52 and u['accept']<=.78
        if not u['fresh']:
            reason = 'sin imágenes nuevas suficientes'
        elif weak or (why=='posible mejora al esperar' and mode(p) in BAD):
            reason = 'cierre débil tras esperar'
        elif not e:
            reason = end['why']
        else:
            return emit(k,e,'aplazada')
        step(k,'abstenerse',reason)
        return None,dict(diag,route='abstención',mode=mode(p),why=reason)
    return None,dict(diag,why='esperar o repetir',route='espera')

def analyze(path):
    m,b,z = observe(path)
    estimate([m],b)
    attach(m,b,path,z)
    return m

def run(path):
    return decide(analyze(path))
