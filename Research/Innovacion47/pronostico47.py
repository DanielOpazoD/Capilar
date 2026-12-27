"""Pronósticos ópticos con fecha, vencimiento y resultado. Sin acceso a etiquetas."""
import numpy as np
from senal47 import TICKS,LAGS,SITES
from calibrar47 import calibration

def rows(s,p):
    if s is None:
        return []
    out = []
    y = s['y']
    for i in np.flatnonzero(s['issued']):
        forecasts,checks = {},{}
        for j,n in enumerate(LAGS):
            k = str(n//2)
            half = np.log(10.)*calibration()[j,0,16:]*p['scale'][i,j]
            forecasts[k] = dict(half90=half.tolist(),due=float(TICKS[i]+n/2),change=p['delta'][i,j].tolist(),
                              scale=p['scale'][i,j].tolist())
            if i>=n and s['issued'][i-n]:
                pred = p['delta'][i-n,j]
                actual = y[i]-y[i-n]
                width = p['scale'][i-n,j]
                err = actual-pred
                checks[k] = dict(origin=float(TICKS[i-n]),actual=actual.tolist(),pred=pred.tolist(),
                   residual=err.tolist(),normalized=(err/(width+.1)).tolist())
        z = p['mean'][i]
        out.append(dict(state=regime(s,p,i),at=float(TICKS[i]),observed=y[i].tolist(),future=forecasts,verified=checks,
                        estimated_deficit=float(z[0]),movement_score=float(z[1]),
                        crossing_score=float(z[2]),resumed_score=float(z[4])))
    return out

def signed(s,p,i):
    # Comprobar acuerdo en las cuatro zonas. Usar residuo normalizado medio
    # sobre cada zona antes de decidir si dos direcciones se contradicen.
    if i<8 or not all(s['issued'][i-n] for n in LAGS):
        return
    q = p['detail'][i]
    change = q[:,:,1]
    surprise = q[:,:,3]
    return dict(err=float(np.mean(abs(surprise))),progress=float(np.median(change[2])),
                surprise=float(np.median(surprise[2])),disagree=float(np.std(surprise[1])),
                maximum=float(abs(surprise).max()))

def regime(s,p,i):
    """Resumen descriptivo de dos intervalos consecutivos, sin inferir un T90."""
    if i<8 or not all(s['issued'][i-n] for n in (2,4,8)):
        return 'acumulando evidencia'
    q = p['detail'][i]
    # Comparar dos bloques de dos segundos, sin sumar varias veces la misma evidencia.
    previous = p['detail'][i-4,1]
    first = float(np.median(previous[:,1]))
    now = float(np.median(q[1,:,1]))
    surplus = float(np.median(q[1,:,3]))
    rate = float(p['mean'][i,1])
    common = s['x'][:,4:16:3]/7.
    glare = float(abs(common[i]-common[i-4]).max())
    if glare>.085 or float(q[1,:,3].std())>2.8:
        return 'luz o movimiento discordante'
    if p['mean'][i,3]>.60:
        return 'sin cambio atribuible'
    if (first<.40 and now>.65 and surplus>.65) or (first<.30 and p['mean'][i,4]>.30 and now>.4):
        return 'posible reanudación'
    if now<.25 and (surplus<-.8 or first>1.):
        return 'freno inesperado'
    if rate>.44 and now>0.:
        return 'avance observado'
    if abs(now)<.50 and abs(first)<.50:
        return 'cambio pequeño sostenido'
    return 'evolución incierta'
