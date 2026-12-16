"""Comparar las predicciones de la referencia histórica aislada con las de la prueba B."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import csv
import sys

import numpy as np
import torch
from observar30 import observe,pose
import observar30
import extraer
from senal30 import features,usable
from predecir31 import parameters,capture,outputs

ROOT = Path(__file__).resolve().parents[2]/'build'


def one(path):
    o = observe(path,pose(ROOT/'r24'))
    return features(o) if usable(o) else None


def check(folder):
    torch.set_num_threads(2)
    assert all(Path(m.__file__).parent.name=='referencia' for m in (observar30,extraer))
    rows = list(csv.DictReader((folder/'Testigo.csv').open(encoding='utf-8-sig')))
    assert len(rows)==2800
    paths = [ROOT/'r32'/('previa'+str((int(r['seed'])-410001)//500))/'clips'/(r['key']+'.mp4') for r in rows]
    with ProcessPoolExecutor(8) as p:
        data = list(p.map(one,paths,chunksize=5))
    keys = [i for i,v in enumerate(data) if v is not None]
    d = ROOT/'r31'
    raw = capture(ROOT/'r30',d,np.stack([data[i] for i in keys]),False)
    result = outputs(raw,parameters(d,31))
    baseline = {i:r['t90_s'] for i,r in zip(keys,result,strict=True) if r}
    ref = {i:float(r['base']) for i,r in enumerate(rows) if r['base']}
    print('Comparados',len(paths),'cifras históricas',len(baseline),'cifras de referencia',len(ref),
          'decisiones diferentes',len(set(baseline)^set(ref)))
    assert set(baseline)==set(ref)
    e = max(abs(v-ref[i]) for i,v in baseline.items())
    print('Máxima diferencia en segundos',e)
    assert e<.0001


if __name__=='__main__':
    check(Path(sys.argv[1]))
