"""Supresión de máximos breves en parches registrados con reloj físico constante."""
from concurrent.futures import ProcessPoolExecutor
import sys
from pathlib import Path
import json
import joblib
import numpy as np
from scipy.ndimage import minimum_filter1d,maximum_filter1d,gaussian_filter1d
from scipy.interpolate import interp1d
from optica27 import decompose,encode
from campo26 import observations
from adaptar28 import endpoints
from recuperacion28 import NAME,register
import contexto28,transitorios28


def excess(t,field):
    grid=np.arange(t[0],t[-1]+.02,.04)
    signal=interp1d(t,field,axis=0,bounds_error=False,fill_value=(field[0],field[-1]))(grid)
    smooth=gaussian_filter1d(signal.astype(float),2.5,axis=0,mode='nearest')
    # Extender ANTES de erosionar. Replicar luego el primer mínimo borraría
    # la parte inicial de una recuperación perfectamente monótona.
    pad=[(60,60)]+[(0,0)]*(smooth.ndim-1)
    low=minimum_filter1d(np.pad(smooth,pad,mode='edge'),61,axis=0,mode='nearest')
    baseline=maximum_filter1d(low,61,axis=0,mode='nearest')[60:-60]
    diff=np.maximum(0.,smooth-baseline)
    return interp1d(grid,diff,axis=0,bounds_error=False,fill_value=(diff[0],diff[-1]))(t)


def corrected(obs):
    out=dict(obs)
    for name in ['aligned','shaft']:
        a=obs[name]
        out[name]=np.clip(a-excess(obs['t'],a),0.,255.)
    return out


def views(o):
    a=corrected(o)
    return encode(decompose(a,False)),encode(decompose(a)),observations(a)


def one(job):
    path,digest=job
    with np.load(path) as data:
        if str(data['digest'])!=digest:
            raise ValueError('Observaciones alteradas')
        return views(dict(data))


def infer(h,z,series):
    from expertos28 import bundle
    from entrenar27 import models,predict
    plain,x,prior=series
    times=[predict(nets,a)[0].mean(0) for nets,a in [
        (bundle(h,'plain'),plain),(models(z,'plain'),plain),
        (bundle(h,'x'),x),(models(z,'x'),x),(models(z,'prior'),prior)]]
    return endpoints(np.column_stack(times),json.loads((h/'modelo.json').read_text())['arms'])


def adjust(p,lo,hi):
    if 'transient' not in p:
        return
    if not np.isfinite([lo,hi]).all():
        raise ValueError('Serie corregida no finita')
    always=p['combined']*p['baseWeight']+(p['localWeight']-p['shaftC'])*lo+p['shaftC']*hi
    p.update(cleanP=float(lo),cleanS=float(hi),always=float(always),
             clean=float(p['transient']+p['flash']*(always-p['transient'])))
    for dst,src in [('guardD','guardC'),('strictD','strictC'),('doubleD','doubleC')]:
        if src in p:
            p[dst]=p['clean']


def predict(h,z):
    import torch
    torch.set_num_threads(3)
    s=NAME
    pred=contexto28.predict(h,z,s,joblib.load(h/'contexto.joblib'))
    keys,hashes,x=transitorios28.load(h,s)
    scores=transitorios28.scores(joblib.load(h/'pulso.joblib'),x)
    active=[]
    for k,d,q in zip(keys,hashes,scores,strict=True):
        if d!=pred[k]['hash']:
            raise ValueError('Cambió el video de origen')
        transitorios28.adjust(pred[k],q)
        if 'transient' in pred[k]:
            active.append(k)
    jobs=[(h/s/'cache'/(k+'.npz'),pred[k]['hash']) for k in active]
    with ProcessPoolExecutor(5) as pool:
        arrays=[np.stack(v) for v in zip(*pool.map(one,jobs,chunksize=6))]
    lo,hi=infer(h,z,arrays)
    for k,a,b in zip(active,lo,hi,strict=True):
        adjust(pred[k],a,b)
    if any(('clean' in p)!=('combined' in p) for p in pred.values()):
        raise ValueError('Cambió la admisión')
    with (h/s/'pred28D.jsonl').open('x') as f:
        for p in pred.values():
            print(json.dumps(p,allow_nan=False),file=f)


if __name__=='__main__':
    register()
    predict(*map(Path,sys.argv[1:3]))
