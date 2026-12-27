"""Entrenamiento solo con el banco aprender. La etiqueta se une tras la inversión."""
from concurrent.futures import ProcessPoolExecutor
import sys
from pathlib import Path
import json
import joblib
import numpy as np
from estado25 import invert
from senal25 import features
from fisica import remaining


def sample(job):
    folder,row = job
    with np.load(folder/'cache'/(row['key']+'.npz')) as data:
        obs = dict(data)
    if str(obs['digest'])!=row['hash']:
        raise ValueError(row['key'])
    if 't' not in obs or obs['t'][0]>.85 or abs(obs['onset']-row['onset'])>.15:
        return None
    state = invert(obs)
    # Muestrear toda la trayectoria, con mayor densidad al principio de la señal.
    t = state['t']+float(obs['onset'])-row['onset']
    ids = np.unique(np.searchsorted(t,np.geomspace(.19,14.5,62)).clip(0,len(t)-1))
    X = features(state)[ids]
    y = remaining(t[ids],row['cfg']['t90'],row['cfg']['shape'])
    if row['control']:
        y *= 0
    return X,y


def train(root):
    from sklearn.ensemble import ExtraTreesRegressor
    folder = root/'aprender'
    rows = list(map(json.loads,(folder/'truth.jsonl').read_text().splitlines()))
    if len(rows)!=288:
        raise ValueError('Faltan escenas')
    with ProcessPoolExecutor(6) as pool:
        records = [x for x in pool.map(sample,((folder,r) for r in rows)) if x is not None]
    X,y = map(np.concatenate,zip(*records))
    model = ExtraTreesRegressor(n_estimators=96,min_samples_leaf=5,max_features=.45,
                                n_jobs=6,random_state=25037).fit(X,y)
    model.n_jobs = 1
    joblib.dump(model,root/'senal.joblib')
    print(len(records),'vídeos',X.shape)


if __name__=='__main__':
    train(Path(sys.argv[1]))
