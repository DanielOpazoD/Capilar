"""Lector experimental ciego. Solo admite video, sin parámetros de simulación."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'Curva22'))
from campo import contact_order, spatial, describe
from extraer import traces
from leer import sample
from rasgos import cross


def linear(rgb):
    x = np.clip(rgb/255,0,1)
    return np.where(x <= .04045, x/12.92, ((x+.055)/1.055)**2.4)


def estimate(t, rgb, ref):
    """Entrada en RGB y tiempo relativo a la retirada identificada por el vídeo."""
    if len(t)<20 or t[-1]<10 or t[0]>.85:
        return {'reason':'tiempo'}
    tail = t >= t[-1]-1.3
    early = t <= t[0]+.13

    def change(samples):
        log = np.log(np.maximum(samples,.002))
        return log-np.median(log[tail],axis=0)

    local = change(linear(rgb))
    diff = local-change(linear(ref))[:,None,:]
    diff8 = change(rgb)-change(ref)[:,None,:]
    # La diferencia de densidades ópticas cancela la exposición compartida.
    channels = np.median(diff[early],axis=0)
    amp = channels[:,1]-channels[:,0]
    valid = (amp>.04) & (channels[:,1]>.07) & (np.max(rgb[early,:,1],axis=0)<250)
    out = {'zones':int(valid.sum()), 'amp':float(np.median(amp))}
    if valid.sum()<4:
        return dict(out,reason='contraste')
    # Descartar reflejos que crecen en rojo tanto como en verde y cambios de signo.
    chroma = np.median(channels[valid],axis=0)
    out.update(red=float(chroma[0]),green=float(chroma[1]),blue=float(chroma[2]))
    if chroma[0]>.54*chroma[1] or chroma[2]<.32*chroma[1]:
        return dict(out,reason='espectro')

    def pool(values):
        return np.mean(values[:,valid,1],axis=1)

    def crossing(s):
        a = np.median(s[early])
        return float(cross(t,s/a)[13]) if a>.01 else None

    s = pool(diff)
    out.update(log90=crossing(s), encoded90=crossing(pool(diff8)),
               single90=crossing(pool(local)))
    strength = np.median(s[early])
    if np.std(s[tail])>.10*strength or abs(np.median(s[-6:]))>.08*strength:
        return dict(out,reason='cola')
    ratio = np.mean(diff[:,valid,1]-diff[:,valid,0],axis=1)
    out['ratioFit'] = fit_curve(t,ratio,early)[0]
    duration, a, shape, err, ok = fit_curve(t,s,early)
    out.update(fit=duration,shape=shape,resid=err,scale=a)
    if not ok or err>.06 or a>2.4 or duration>.75*t[-1]:
        return dict(out,reason='ajuste')
    return dict(out,trial90=duration,reason='candidato')


def fit_curve(t,s,early):
    strength = np.median(s[early])
    if strength<=.01:
        return None, None, None, None, False
    # Ajuste flexible a todos los instantes visibles. Origen temporal fijo.
    def residual(x):
        scale, duration, shape, offset = x
        return scale*10**(-(t/duration)**shape)+offset-s/strength

    fit = least_squares(residual, [1, np.clip(cross(t,s/strength)[13],.4,10),1.,0],
                        bounds=([.65,.18,.6,-.1],[3.,13.,2.6,.1]),loss='soft_l1',f_scale=.035)
    a, duration, shape, offset = fit.x
    err = float(np.median(abs(fit.fun)))
    return float(duration), float(a), float(shape), err, fit.success


def analyze(path):
    prev = describe(path)
    if prev is None:
        return {'reason':'localización'}
    result = {k:prev[k] for k in ['raw90','corrected90','onset','x','y','r']}
    t,im,seed,fps = sample(path)
    z = traces(t,im,seed,fps,contact=contact_order)
    keep = (z['t']>=.16)&(z['q']>.95)
    roi = spatial(im[-len(z['t']):],z['u'],z['v'],z['geometry'][0])
    return dict(result, **estimate(z['t'][keep],roi[keep,:,::-1],z['c'][keep,6,::-1].astype(float)))


def run(path):
    return dict(key=path.stem,hash=sha256(path.read_bytes()).hexdigest(),**analyze(path))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--jobs',type=int,default=6)
    args = parser.parse_args()
    files = sorted(args.folder.glob('*.mp4'))
    if not files:
        raise ValueError('Faltan vídeos')
    with ProcessPoolExecutor(args.jobs) as pool, args.output.open('x') as out:
        for row in pool.map(run,files):
            print(json.dumps(row,allow_nan=False),file=out,flush=True)
