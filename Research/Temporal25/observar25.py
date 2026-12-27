"""Observaciones ciegas, sin nombre de condición ni tiempo de referencia."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import joblib
from leer import sample
from extraer import traces
from campo import contact_order
from muestreo24 import fields
import lector24


def observe(path,pose_model):
    obs = fields(path,pose_model)
    if 'tip' in obs:
        obs['tip'] = np.array(obs['tip'])
    if 't' not in obs:
        return obs
    # Se conserva exactamente la selección de cuadros del lector previo,
    # añadiendo la trayectoria y calidad del registro antes de descartar el vídeo.
    t,im,j,fps = sample(path)
    z = traces(t,im,j,fps,contact=contact_order)
    keep = (z['t']>=.16)&(z['q']>.95)
    if not np.array_equal(z['t'][keep],obs['t']):
        raise ValueError('El seguimiento no reproduce las observaciones')
    obs.update(xy=np.column_stack([z['u'][keep],z['v'][keep]]),
               quality=z['q'][keep],fps=fps)
    return obs


def init(folder):
    global POSE
    lector24.init(folder)
    POSE = joblib.load(folder/'pose.joblib')


def cache(job):
    path,target = job
    obs = observe(path,POSE)
    old = lector24.read(obs,lector24.MODEL,lector24.ANGULAR,lector24.GATE,True)
    np.savez(target/(path.stem+'.npz'),**obs,baseline=old.get('adapted') or np.nan,
             vote=old.get('vote',0.),digest=sha256(path.read_bytes()).hexdigest())


if __name__=='__main__':
    folder,root = map(Path,sys.argv[1:])
    clips = sorted((folder/'clips').glob('*.mp4'))
    if not clips:
        raise ValueError('No se encontraron videos')
    dest = folder/'cache'
    dest.mkdir(exist_ok=False)
    with ProcessPoolExecutor(6,initializer=init,initargs=(root,)) as pool:
        list(pool.map(cache,((p,dest) for p in clips),chunksize=5))
    print(folder.name,len(clips),flush=True)
