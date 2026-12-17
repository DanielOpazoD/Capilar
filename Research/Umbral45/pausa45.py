"""45B. Reloj condicional a evidencia de cruce. Nunca crear una cifra con el reloj."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from politica45 import config,decisions,allow_legacy,veto,SLOW
from banco45 import ROOT

CLOCK = ('ct','pt','signal','net','color','fase_early','early','fase_passage','red_done','red_debt',
         'red_sd','color_sd','luz_exc','color_debt','amp','core','tip','rank_rho','rank_change',
         'rank_slope','rank_amp','rank_weight','p','moving','now','unc','halt','sigma',
         'pre_d','pre_delta','pre_field','pre_core','mid_d','mid_delta','mid_field','mid_core',
         'mid_edge','mid_near','mid_far','mid_p','mid_halt','mid_err','peak','leve2','leve4',
         'leve8','leve16','step2','step4','step8','step16','field2','field4','field8','field16',
         'tip2','tip4','tip8','tip16','rank2','rank4','rank8','rank16','calidad_std')
CONTRAST = ('p','halt','moving','now','empty','red_stalled','red_debt','color_debt','color_done',
        'fase_d','fase_drop','fase_passage','fase_change','pre_delta','mid_delta','mid_d',
        'mid_p','mid_field','mid_core','mid_tip','mid_halt','front','beyond','peak','leve4',
        'step4','step8','step16','field2','field4','field8','field16','rank2','rank4','rank8',
        'rank16','tip2','tip4','tip8','rank_change','rank_slope','luz_rate','luz_change')


def evidence(v,visits):
    # Separar la estimación de fecha del permiso para cerrar. El tiempo
    # disponible y los relojes previos solo se usan para la fecha.
    d = v['data']
    delay = v['end']-v['t']
    raw = [v['t'],delay]
    chroma = [d[k] for k in CLOCK]
    for k in ('step','field','tip','rank'):
        u = [d[k+str(j)] for j in (2,4,8,16)]
        chroma.extend(np.diff(u))
    for back in (2,5,9):
        h = next((a for a in reversed(visits) if a['at']<=v['at']-back),None)
        if h is not None:
            q = h['data']
            chroma.extend([h['t']-v['t'],q['halt'],q['moving'],q['now'],q['p'],q['amp']-d['amp']])
        else:
            chroma.extend([0.]*6)
    return raw+chroma


def contrast(v):
    return [v['data'][k] for k in CONTRAST]


def rank(v,model):
    x = np.array(contrast(v))
    return float(((x-model['center'])/model['width']).clip(-3.,3.)@model['projection'])


def regress(x,model):
    f,lim,l,r,value = [model[k] for k in ('feat','threshold','left','right','values')]
    i = np.arange(len(f))
    nodes = np.zeros(len(f),dtype=int)
    a = np.asarray(x,dtype='f')
    for _ in range(10):
        nodes = np.where(a[f[i,nodes]]<=lim[i,nodes],l[i,nodes],r[i,nodes])
    return value[i,nodes]


def correct(e,v,views,model,weight=.90):
    if not v or e['t90']<=5. or v['t']<5. or abs(v['t']-e['t90'])>2.:
        return e
    delta = regress(evidence(v,views),model)
    t = (1.-weight)*e['t90']+weight*(v['t']+float(delta.mean()))
    # No poner el cruce sobre la última muestra ni desplazarlo a tiempo oculto.
    t = np.clip(t,max(4.50,e['t90']-3.),min(e['t90']+6.,v['end']-.5))
    if t<4.5 or t>=v['end']:
        return e
    s = max(.60,.045*t,float(delta.std()))
    return dict(e,t90=float(t),raw=e['t90'],spread=s,interval=s*float(model['factor']))


@lru_cache(None)
def read_model():
    path = ROOT/'pausa.npz'
    sha = Path(__file__).with_name('pausa45.sha256').read_text().split()[0]
    if sha256(path.read_bytes()).hexdigest()!=sha:
        raise ValueError('El modelo temporal ha cambiado.')
    with np.load(path,allow_pickle=False) as f:
        return {k:f[k] for k in f.files}


def compatible(v,model):
    if not v:
        return False
    d = v['data']
    return (v['score']>.64 and rank(v,model)>float(model['margin'])+1.50 and
            d['p']>.56 and d['halt']<.36 and d['amp']>.045 and d['rank_rho']>.33
            and d['loc']<=.50 and d['onset']<=.16 and not veto(v,.12))


def event(original,views,model,mode='45B'):
    # En C solo es posible recuperar un cierre que ya emitía 44.
    # No se toma ninguna decisión al margen de 44 y 45.
    cfg = config()
    by_tick = {v['at']:v for v in views}
    for k,e,_ in decisions(original,views,cfg):
        v = by_tick.get(k)
        if e is None and mode=='45C' and original and original['at']==k and compatible(v,model):
            e = original
        if e:
            out = correct(e,v,views,model)
            if 'raw' in out and 'instant' in out:
                out = dict(out,instant=out['onset']+out['t90'])
            return out
    return None
