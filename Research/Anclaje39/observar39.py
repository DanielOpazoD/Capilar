"""Separar la inferencia sin etiquetas de la evaluación por archivo y el ajuste del modelo."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import sys
import time
import numpy as np
import torch
from banco39 import frames,ROOT,OLD,seeds
from prefijos39 import AXIS
from observar38 import single
from inferir37 import initial_frame
from senales39 import batch
from extraer39 import series,folder,extract


def save(path,data):
    partial = path.with_suffix('.part')
    partial.write_text(json.dumps(data,allow_nan=False,ensure_ascii=False)+'\n')
    partial.replace(path)


def snapshots(observations):
    timeline,items,targets = [],[],[]
    for r,x,rest in observations:
        node = dict(meta=r)
        if x is not None:
            targets.append(node)
            items.append((r,x,rest))
        timeline.append(node)
    for target,row in zip(targets,batch(items),strict=True):
        target['obs'] = row
    return timeline


def train_views(key,r,x,ref):
    # Aumento de datos solo para entrenar. La trayectoria se obtuvo en el registro largo.
    # Se ocultan las muestras posteriores a cada horizonte. Ninguna métrica usa estas vistas.
    if x is None:
        return []
    gen = np.random.default_rng(int(key[:12],16))
    views = []
    for tick in np.arange(4.5,34.,4.)+gen.uniform(-1.4,1.4):
        if tick>r['last']+.5:
            continue
        a = x.copy()
        a[AXIS>tick] = 0.
        if a[:,-1].sum()>=10:
            views.append((r,a,ref))
    return snapshots(views)


def prepare(job):
    bank,k = job
    torch.set_num_threads(1)
    dest = ROOT/bank/'vistas'/(k+'.json')
    if dest.exists():
        return
    if bank=='curso':
        with np.load(OLD/bank/(k+'.npz')) as f:
            records = json.loads(str(f['records']))
            it = iter(f['matrices'])
            result = {}
            for rec in records:
                key = rec['key']
                x = next(it) if not rec['reason'] else None
                r = {v:rec[v] for v in ('reason','onset','contact','radius_px','last') if v in rec}
                result[key] = train_views(key,r,x,initial_frame(folder(bank)/(key+'.mp4')))
    else:
        video = folder(bank)/(k+'.mp4')
        if bank=='formar':
            meta,x = single(video)
            result = {k:train_views(k,meta,x,initial_frame(video))}
        else:
            extract((bank,video))
            result = {k:snapshots(series(ROOT/bank/'series'/(k+'.npz')))}
    save(dest,result)


def run(bank,pool):
    path = ROOT/bank
    (path/'series').mkdir(exist_ok=True,parents=True)
    (path/'vistas').mkdir(exist_ok=True)
    files = [p.stem for p in sorted((OLD/'curso').glob('*.npz'))] if bank=='curso' else [
        row['key'] for row in frames(bank)]
    start = time.monotonic()
    for i,_ in enumerate(pool.map(prepare,[(bank,k) for k in files]),1):
        if i%30==0 or i==len(files):
            print(bank,i,len(files),round(time.monotonic()-start,1),flush=True)


def examples(bank):
    for spec in frames(bank):
        k = str(spec['seed']) if bank=='curso' else spec['key']
        bundle = json.loads((ROOT/bank/'vistas'/(k+'.json')).read_text())
        yield spec,bundle[spec['key']]


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        for name in sys.argv[1:]:
            run(name,pool)
