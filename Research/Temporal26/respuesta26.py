"""Hipótesis alternativa de respuesta tonal sin información del generador."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import numpy as np
from campo26 import valid,observations
import lector24
import protegido25


def tone(rgb):
    # Invertir de forma aproximada una curva con compresión en luces altas.
    # La mezcla de canales se aproxima por pérdida uniforme de saturación.
    u=np.clip(rgb.astype(float)/255.,0.,1.)**2.45
    linear=u/(1.20-.52*u)
    gray=linear.mean(axis=-1,keepdims=True)
    light=np.clip(gray+1.17*(linear-gray),0.,1.)
    encoded=np.where(light<=.0031308,12.92*light,1.055*light**(1/2.4)-.055)
    return (255.*encoded).astype('f')


def correct(o):
    return dict(o,**{k:tone(o[k]) for k in ('aligned','central','shaft','background')})


def init(a,b):
    lector24.init(a)
    protegido25.init(b)


def estimate(o):
    if not valid(o):
        return dict(why='registro'),None
    z=correct(o)
    reader=lector24.read(z,lector24.MODEL,lector24.ANGULAR,lector24.GATE,True)
    z.update(baseline=reader.get('adapted') or np.nan,vote=reader.get('vote',0.))
    result=protegido25.protected(z,protegido25.SENSOR,protegido25.MODELS)
    if 'value' not in result:
        return dict(why=reader.get('reason','sin señal')),None
    return dict(why='cifra',old=result['value'],vote=z['vote']),observations(z)


def one(path):
    with np.load(path) as f:
        o=dict(f)
    result,x=estimate(o)
    return dict(result,key=path.stem,hash=str(o['digest'])),x


def generate(w,a,b,s):
    files=sorted((w/s/'cache').glob('*.npz'))
    with ProcessPoolExecutor(6,initializer=init,initargs=(a,b)) as pool:
        data=list(pool.map(one,files,chunksize=4))
    keys=[r['key'] for r,x in data if x is not None]
    with (w/s/'respuesta.jsonl').open('x') as f:
        for row,x in data:
            print(json.dumps(row,allow_nan=False),file=f)
    np.savez(w/(s+'-respuesta.npz'),keys=keys,x=np.stack([x for _,x in data if x is not None]))
    print(s,len(keys),flush=True)


if __name__=='__main__':
    for s in sys.argv[4:]:
        generate(*map(Path,sys.argv[1:4]),s)
