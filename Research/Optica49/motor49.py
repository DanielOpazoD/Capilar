"""Lectura de un único video. No recibe el modo de cámara ni etiquetas de simulación."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
from base49 import ROOT,HERE
from referencia48 import variants
from optica49 import optical,support
from trazas49 import frame
from prefijo49 import prefix,design,residual
from luz49 import network
from reloj49 import channels,clock,forest
from distribucion49 import nets,posterior

ARMS = ('48T','48C','49T','bruto','49')
EPS = 1.e-7

@lru_cache(None)
def weights(name):
    path = ROOT/(name+'.npz')
    seals = {k:h for h,k in (line.split() for line in (HERE/'modelos.sha256').read_text().splitlines())}
    if sha256(path.read_bytes()).hexdigest()!=seals[path.name]:
        raise ValueError('Verificar pesos de '+name)
    with np.load(path,allow_pickle=False) as src:
        return dict(src)

@lru_cache(None)
def light():
    return network(weights('luz'))

@lru_cache(None)
def experts(name):
    return nets(weights(name+'-dist'))

def revise(prev,x,info,correct):
    f = design(x,info,light() if correct else None,weights('luz'))
    delta,s = residual(f,weights('prefijo' if correct else 'prefijo-bruto'))
    value = prev['t90']+float(np.clip(.6*delta[0],-.55,.55))
    age = min(prev['at']-prev['onset'],max(.01,value))
    return dict(prev,t90=age,instant=prev['onset']+age,ajuste49=age-prev['t90'],
                mezcla_sd=float(s[0]))

def extra(m,b,rgb,rest,f,g,correct):
    # Aceptar o vetar una hora calculada sin el color inicial.
    arm = 'reloj' if correct else 'bruto'
    trees = weights(arm)
    t,sd,p = [float(u[0]) for u in clock(f,g,trees)]
    h = dict(indice=p,dispersion=sd,amplitud=float(f[0,0]))
    if not rest.any():
        return None,dict(h,motivo='sin reposo')
    if f[0,0]<=4.:
        return None,dict(h,motivo='contraste pequeño')
    if p<.995:
        return None,dict(h,motivo='recuperación ambigua')
    if sd>=1.32:
        return None,dict(h,motivo='tiempos discordantes')
    margins = []
    for sign in (-1.,1.):
        pre = rest.copy()
        pre[:,:50,0] += sign/255.
        pre[:,:50,2] -= sign/255.
        alt = support(rgb,pre.clip(0.,1.))
        margins.append(float(forest(np.c_[f,alt],trees,'p').mean()))
    if min(margins)<.95:
        return None,dict(h,motivo='sensible al reposo',margen=margins)
    med,lo,hi = [float(u[0]) for u in posterior(f,experts(arm),weights(arm+'-dist'))]
    age = .5*(med+t)
    if m['onset']+age>b['at']+EPS:
        return None,dict(h,motivo='fuera del tramo visible')
    e = dict(at=b['at'],onset=m['onset'],contact=m['contact'],radius=m['radius'],
             t90=age,instant=m['onset']+age,branch='óptica 49' if correct else 'sin corrección 49',
             spread=sd,interval=max(age-lo,hi-age),q10=lo,q90=hi)
    return e,dict(h,motivo='adicional',margen=margins,bosque=t,red=med)

def decide(old,z,diagnostic=False):
    refs,_ = variants(old,z)
    prev = refs['48T']
    out = {'48T':prev,'48C':refs['48C'],'49T':prev,'49':prev,'bruto':prev}
    v = prefix(z,old) if prev else None
    if v:
        x,info = optical(v[0][None]),v[1][None]
        out['49'] = out['49T'] = revise(prev,x,info,True)
        out['bruto'] = revise(prev,x,info,False)
    diag = dict(motivo='previa' if prev else 'sin mapa a plazo')
    # Las gráficas completas del estudio quedan aisladas de las cifras tempranas.
    if prev and not diagnostic and (not z or prev['at']<=z['m']['onset']+9.8+EPS):
        return out,diag
    b = frame(z)
    if not b:
        return out,diag
    rgb,rest = b['rgb'][None],b['rest'][None]
    d = dict(x=optical(rgb),q=b['quality'][None])
    g = support(rgb,rest)
    for arm,correct in [('bruto',False),('49',True)]:
        f,c = channels(d,light(),weights('luz'),correct)
        if diagnostic:
            diag['clean' if correct else 'raw'] = c[0].tolist()
        if prev and prev['at']<=b['at']+EPS:
            continue
        e,h = extra(z['m'],b,rgb,rest,f,g,correct)
        if e:
            out[arm] = e
        if correct:
            diag.update(h)
    return out,diag
