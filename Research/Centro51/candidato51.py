"""Candidato de laboratorio. Mismo objetivo y fecha de emisión, dos decisiones separadas."""
import numpy as np
from base51 import open_video
from banco47 import decode
from curvas51 import deadline,observe,EPS
from datos51 import group,inputs
from combinaciones51 import infer
from verificar51 import same as matches

def dispatch(e,h,p,m,anchor,expand=True):
    """Solo lee información observable en una toma. No recibe la verdad del simulador."""
    if p is None:
        return e,'sin mapa'
    if e and e['at']<=p['at']+EPS:
        if not p['prior'] or abs(e['at']-p['at'])>EPS or abs(e['onset']-p['at']+p['span'])>.25:
            return e,'otra referencia'
        # La corrección aprendida ya incorpora la cifra previa. No se le da un segundo voto.
        delta = .5*(p['correction']+p['average'])
        change = .65*np.clip(delta,-.85,.85)+.35*(p['net']-e['t90'])
        value = float(np.clip(e['t90']+np.clip(change,-.85,.85),.01,e['at']-e['onset']))
        return dict(e,t90=value,instant=e['onset']+value,via51='ajuste',centro51=anchor,
                   original51=e['t90'],dispersion51=p['spread']),'ajuste'
    if not expand:
        return e,'solo ajuste'
    if not 9.8-EPS<=p['span']<=10.+EPS or not p['has']:
        return e,'sin plazo o sin reposo'
    if h['motivo'] not in ('recuperación ambigua','tiempos discordantes','sensible al reposo'):
        return e,'sin apoyo previo'
    if h.get('indice',0.)<.98 or min(h.get('margen',[1.]))<.93:
        return e,'veto previo'
    if p['p']<.85:
        return e,'veto doble'
    if p['contrast']<8. or p['sd']>=1.35 or p['wide']>2.75:
        return e,'poca señal o dispersión alta'
    candidate = .5*(p['clock']+p['net'])
    if abs(p['net']-p['clock'])>=.80 or abs(p['raw']-candidate)>1.50:
        return e,'relojes discrepantes'
    if not 0.<candidate<=p['span'] or abs(m['onset']+p['span']-p['at'])>EPS:
        return e,'fuera del prefijo'
    # La intensidad de contraste y la dispersión son filtros técnicos sin calibración clínica.
    return dict(at=p['at'],onset=m['onset'],instant=m['onset']+candidate,contact=m['contact'],
        radius=m['radius'],t90=candidate,branch='centro óptico 51',via51='adicional',centro51=anchor,
        spread=p['sd'],interval=max(.5*p['wide'],p['sd'])),'adicional'

def run(path):
    z,(e,h) = open_video(path)
    at = deadline(z,e)
    if at is None:
        return e
    d,_ = observe(path,z,at)
    if not d:
        return e
    p = infer(group([inputs(d,e)]),0)[0]
    return dispatch(e,h,p,z['m'],(d['base']+d['shift']).tolist())[0]
