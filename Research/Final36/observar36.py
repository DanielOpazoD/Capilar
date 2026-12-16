"""Medición del segmento visible. Se relocaliza el sitio usando solo ese prefijo."""
from pathlib import Path
import numpy as np
import cv2 as cv
from extraer33 import anatomy,decode,sampled,paired,BUILD
from campos35 import grid

ROOT=BUILD/'r36'
MIN=2.40


def supported(o):
    t=o.get('t')
    return (t is not None and len(t)>=24 and np.isfinite(t).all() and t[0]<=.85 and t[-1]>=MIN
            and np.all((np.diff(t)>0)&(np.diff(t)<=.85))
            and all(k in o and np.isfinite(o[k]).all() for k in
                    ('aligned','central','shaft','background','tip','xy','quality')) and o['tip'][2]>1)


def observe(t,im,precise):
    if len(t)<12:
        return dict(reason='archivo insuficiente'),None
    try:
        frames=sampled(t,im)
        o,reason,stats=anatomy(frames,BUILD/'r32',eligible=supported)
        if reason or o is None:
            return dict(reason=reason or 'sin apoyo'),None
        obs=paired(t,precise,o,with_legacy=False)
        x=grid(obs,minimum=MIN,samples=10)
        meta=dict(reason='',onset=float(o['onset']),last=float(o['t'][-1]),
                  **{k:float(v) for k,v in stats.items()})
        j=np.argmin(abs(o['t']-.65))
        radius=float(o['tip'][2])
        center=o['xy'][j]+np.asarray(o['pose'][3:5])*radius
        meta.update(contact=center.tolist(),radius_px=radius)
        return meta,x
    except (ValueError,cv.error,IndexError) as e:
        return dict(reason='señal insuficiente',detail=str(e)[:128]),None


def single(path):
    if not Path(path).is_file():
        return dict(reason='archivo inexistente'),None
    try:
        return observe(*decode(path))
    except (ValueError,cv.error):
        return dict(reason='archivo no legible'),None
