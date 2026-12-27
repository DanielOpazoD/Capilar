"""Cruce isotónico de la curva de déficit. Diagnóstico independiente de la mezcla."""
import numpy as np
from scipy.optimize import isotonic_regression
from campos35 import AXIS


def crossing(visible,curves):
    mask=visible.astype(bool)
    if mask.sum()<2:
        return None
    t=AXIS[mask]
    d=.5*(np.asarray(curves['tejido'])+np.asarray(curves['ritmo']))
    v=isotonic_regression(d[mask],increasing=False).x
    j=np.flatnonzero(v<=.10)
    if not len(j) or j[0]==0:
        return None
    i=j[0]
    if t[i]-t[i-1]>.6:
        return None
    return float(t[i-1]+(t[i]-t[i-1])*(v[i-1]-.10)/(v[i-1]-v[i]))


def agreement(d,curves,estimate):
    t=crossing(d['seen'],curves)
    end=float(AXIS[d['seen']>0][-1])
    return dict(cruce_isotonico_s=t,ultimo_dato_s=end,
                diferencia_s=None if t is None else float(t-estimate),
                nota='Cruce del déficit estimado por las redes ópticas. Solo para diagnóstico del modelo.')
