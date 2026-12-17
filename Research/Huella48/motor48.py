"""Capilar 48. Las variables de entrenamiento y la verdad del simulador no entran aquí."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import numpy as np
from banco48 import ROOT
from observar48 import describe,EPS

MODEL = ROOT/'modelo48.npz'
DEPTH = 20
VIEWS = ('global','espacial')

@lru_cache(None)
def weights():
    seal = Path(__file__).with_name('modelo.sha256').read_text().split()[0]
    if sha256(MODEL.read_bytes()).hexdigest()!=seal:
        raise ValueError('Pesos distintos del modelo fijado')
    with np.load(MODEL,allow_pickle=False) as src:
        return dict(src)

def forest(x,m,name):
    f,c,l,r,v,root = [m[name+k] for k in 'fclrvz']
    pos = np.broadcast_to(root,(len(x),len(root)))
    rows = np.arange(len(x))[:,None]
    x = x.astype('f')
    for _ in range(DEPTH):
        pos = np.where(x[rows,f[pos]]<=c[pos],l[pos],r[pos])
    return v[pos]

def features(d,view):
    x = d['base']
    if view=='espacial':
        x = np.c_[x,d['spatial'],d['detail']]
    # Los únicos datos previos al contacto entran al veto de reposo.
    return x,np.c_[x,d['guard']]

def inference(d,m,view):
    x,g = features(d,view)
    t = forest(x,m,view+'t')[:,:,0]
    quality = forest(g,m,view+'g')[:,:,0].mean(1)
    return np.median(t,1),t.std(1),quality

def reason(d,estimate,sd,p,view):
    if not d['has']:
        return 'sin control de reposo'
    if d['amp']<=4.:
        return 'cambio pequeño'
    if p<.96:
        return 'recuperación ambigua'
    if sd>1.5:
        return 'relojes discordantes'
    if view=='espacial':
        start,hole,n,visible,effective,variation = d['observed'][:6]
        if visible<12 or effective<8 or hole>.45 or variation>3.:
            return 'apoyo espacial insuficiente'
    return 'aceptada'

def adjusted(prev):
    if not prev or prev['branch']!='rápido':
        return prev
    # Corrección parcial del adelanto de la rama rápida. Mantiene el instante
    # de emisión y nunca proyecta más allá del último cuadro de esa visita.
    dt = min(.15,max(0.,prev['at']-prev['instant']))
    return dict(prev,t90=prev['t90']+dt,instant=prev['instant']+dt,ajuste48=dt)

def apply(prev,z,d,m,view='espacial'):
    legacy = adjusted(prev)
    if prev:
        onset = min(prev['onset'],z['m']['onset']) if z else prev['onset']
        if prev['at']>onset+10.+EPS:
            legacy = None
    if not d:
        return legacy,dict(motivo='sin mapa a plazo')
    a = {k:np.atleast_1d(v)[None] for k,v in d.items()}
    t,s,p = [float(value[0]) for value in inference(a,m,view)]
    why = reason(d,t,s,p,view)
    im = z['m']
    diag = dict(motivo=why,indice=p,dispersion=s,soporte=d['observed'].tolist(),
                orientacion=forest(a['orientation'],m,'dir').mean(1)[0].tolist())
    if legacy and legacy['at']<=d['at']+EPS:
        diag['motivo'] = 'previa'
        return legacy,diag
    if why!='aceptada' or im['onset']+t>d['at']+EPS:
        return legacy,diag
    e = dict(at=d['at'],onset=im['onset'],contact=im['contact'],radius=im['radius'],
             t90=t,instant=im['onset']+t,branch='huella 48',spread=s,interval=float(m[view+'band']))
    return e,diag

def decide(prev,z):
    return apply(prev,z,describe(z),weights())
