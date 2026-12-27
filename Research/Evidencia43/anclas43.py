"""Conservar las observaciones de la misma zona durante toda la toma."""
from statistics import median
import numpy as np
from politica41 import same
from evidencia43 import crossing


def same_track(a,x):
    u,b = a['m'],x['m']
    # La ventana entre visitas puede superar cuatro segundos. Exigir igual
    # contacto, escala y retirada y volver a medir el cambio en la vista actual.
    return same(dict(u,radius=u['radius_px'],tick=b['tick']),dict(b,radius=b['radius_px']))


def track(x,past):
    z = x.get('inc')
    if z is None or len(z)<7 or not x.get('signal'):
        return None
    now = x['signal']['d']
    end = x['m']['onset']+z[-1,0]
    # No sobrescribir un déficit con el nivel de una visita más tardía.
    remaining = now
    peak = 0.
    anchors = 0
    for a in past:
        if not a.get('signal') or not len(a.get('inc',())) or not same_track(a,x):
            continue
        amount = median([a['net']['debt'],a['color']['debt'],a['signal']['d']])
        t = a['m']['onset']+float(a['inc'][-1,0])
        if end-t<.8 or not .10<amount<.27:
            continue
        i = np.argmin(abs(z[:,0]-(t-x['m']['onset'])))
        if abs(z[i,0]-(t-x['m']['onset']))>.26:
            continue
        m,s = map(float,z[i,1:3])
        remaining = max(remaining,amount-max(0.,m-.25*s))
        peak = max(peak,m-.25*s)
        anchors += 1
    return dict(debt=remaining,peak=peak,anchors=anchors)


def backward(x):
    z = x.get('inc')
    if z is None or len(z)<7 or not x.get('signal'):
        return None
    return crossing(z[:,0],z[:,1]+x['signal']['d'],.10)
