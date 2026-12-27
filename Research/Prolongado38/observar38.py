"""Malla larga con una vista exacta de las 106 muestras del comparador."""
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
from observar36 import sampled, anatomy, supported, paired, BUILD, decode, grid, MIN

ROOT = BUILD/'r38'
AXIS = .25 + .20*np.arange(176, dtype='f')


def extend(o):
    x = grid(o,minimum=MIN,samples=10)
    out = np.zeros((len(AXIS),x.shape[-1]),'f')
    out[:106] = x
    t = o['t']
    if t[-1] < AXIS[106]-1.e-5:
        return out
    rgb = o['a'].reshape(len(t),261)
    xy = (o['xy']-o['xy'][0])/max(1.,float(o['tip'][2]))
    y = np.column_stack([rgb/255.,xy,o['quality']]).astype('f')
    y = gaussian_filter1d(y,.87,axis=0,mode='nearest')
    a = AXIS[106:]
    j = np.searchsorted(t,a).clip(1,len(t)-1)
    w = np.clip((a-t[j-1])/(t[j]-t[j-1]),0.,1.).astype('f')[:,None]
    out[106:,:-1] = y[j-1]*(1.-w)+y[j]*w
    out[106:,-1] = (np.minimum(abs(t[j]-a),abs(t[j-1]-a))<.12)&(a<=t[-1]+1.e-5)
    if not np.isfinite(out).all():
        raise ValueError('Serie de color no finita')
    return out


def observe(t,im,precise):
    if len(t)<12:
        return dict(reason='archivo insuficiente'),None
    try:
        o,reason,stats = anatomy(sampled(t,im),BUILD/'r32',eligible=supported)
        if reason or o is None:
            return dict(reason=reason or 'sin apoyo'),None
        x = extend(paired(t,precise,o,with_legacy=False))
        j = np.argmin(abs(o['t']-.65))
        radius = float(o['tip'][2])
        center = o['xy'][j]+np.asarray(o['pose'][3:5])*radius
        return dict(reason='', onset=float(o['onset']), last=float(o['t'][-1]),
                    contact=center.tolist(), radius_px=radius, **{k:float(v) for k,v in stats.items()}),x
    except (ValueError,cv.error,IndexError) as exc:
        return dict(reason='señal insuficiente',detail=str(exc)[:128]),None


def single(path):
    if not Path(path).is_file():
        return dict(reason='archivo inexistente'),None
    try:
        return observe(*decode(path))
    except (ValueError,cv.error):
        return dict(reason='archivo no legible'),None
