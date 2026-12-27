"""Lectura temporal sobre el soporte estricto de la compensación continua de la ronda 24."""
from pathlib import Path
import json
import sys
from concurrent.futures import ProcessPoolExecutor
import joblib
import numpy as np
from secuencia25 import trajectory,decode
from leer25 import infer


def init(root):
    global SENSOR,MODELS
    SENSOR = joblib.load(root/'senal.joblib')
    MODELS = joblib.load(root/'temporal.joblib')


def protected(obs,sensor,models,check=False):
    baseline = float(obs['baseline'])
    if not np.isfinite(baseline):
        return dict(reason='sin lectura 24')
    if 't' not in obs or obs['t'][0]>.85 or obs['t'][-1]<10 or np.max(np.diff(obs['t']))>.85:
        return dict(reason='tiempo')
    # Una predicción supervisada por sí sola no demuestra recuperación.
    # Antes de decodificar se exige amplitud de color en los datos de entrada.
    def candidate(data):
        t = data['t']
        a = np.median(data['aligned'][t<t[0]+.21],axis=0)
        b = np.median(data['aligned'][t>=t[-1]-1.4],axis=0)
        if np.median(np.max(abs(a-b),axis=1))<3.:
            return None
        direct,relative,anchor = decode(models,trajectory(data,sensor))
        return dict(direct=direct,relative=relative,anchor=anchor,value=.5*(direct+relative))
    out = candidate(obs)
    if out is None:
        return dict(reason='amplitud')
    if check:
        stretched = dict(obs,t=obs['t']*1.25)
        flat = dict(obs,aligned=np.broadcast_to(obs['aligned'][-1],obs['aligned'].shape))
        out['stretch'] = (candidate(stretched) or {}).get('value')
        out['flat'] = (candidate(flat) or {}).get('value')
    return dict(out,reason='cifra')


def one(job):
    path,check = job
    with np.load(path) as data:
        obs = dict(data)
    old = float(obs['baseline'])
    prev = infer(obs,SENSOR,detail=True)
    return dict(key=path.stem,hash=str(obs['digest']),old=old if np.isfinite(old) else None,
                curves=prev.get('curves'),first=prev.get('value'),onset=prev.get('onset'),
                **protected(obs,SENSOR,MODELS,check))


if __name__=='__main__':
    root,split = Path(sys.argv[1]),sys.argv[2]
    paths = sorted((root/split/'cache').glob('*.npz'))
    if not paths:
        raise ValueError('Sin datos')
    with ProcessPoolExecutor(7,initializer=init,initargs=(root,)) as pool,(root/split/'segundo.jsonl').open('x') as out:
        for r in pool.map(one,((p,split=='confirmar') for p in paths),chunksize=4):
            print(json.dumps(r,allow_nan=False),file=out)
    print(split,len(paths),flush=True)
