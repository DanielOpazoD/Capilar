"""Dos familias de relojes. La evidencia espacial solo modifica una propuesta ya observada."""
import numpy as np
import arbitro54,huella54
from rasgos54 import BASE,NAMES
from riesgo54 import infer,load_weights
from contraste54 import other,signals
LABELS = NAMES+('malla anatómica',)

def combine(t,v,visible):
    # Ventaja del reloj espacial en acierto y pérdida pareada. Un veto no modifica los segundos.
    balance = .45+1.45*(v[:,8]-v[:,6])+.50*v[:,0]
    w = np.where(visible>=.75,balance.clip(0.,.90),0.)
    return (1.-w)*t[:,BASE]+w*t[:,-1],w

def choices(d,anatomy):
    q = huella54.predict(anatomy)
    x,t = other(d,q)
    v = signals(x,load_weights('contraste.sha256'))
    seconds,weights = combine(t,v,q['visible'])
    # Las dos evaluaciones adicionales de confianza solo se necesitan en el control final.
    ids = np.flatnonzero(d['span']>=9.8-1.e-7)
    support = [None]*len(t)
    if len(ids):
        a = infer(d,ids,load_weights('pares.sha256'))
        b = arbitro54.predict({k:z[ids] for k,z in d.items()})
        for i,j in enumerate(ids):
            support[j] = float(.50*a['correct'][i,BASE]+.50*b['skill'][i])
    out = []
    for j,w in enumerate(weights):
        k = -1 if w>.5 else BASE
        label = 'se mantiene la mezcla de 53' if w==0. else f'{100*(1.-w):.0f} % mezcla de 53 y {100*w:.0f} % malla'
        out.append(dict(time=float(seconds[j]),label=label,winner=LABELS[k],support=support[j],
             times=t[j].tolist(),weight=float(w),visible=float(q['visible'][j]),
             skill=v[j,6:9].tolist(),advantage=float(v[j,0])))
    return out
