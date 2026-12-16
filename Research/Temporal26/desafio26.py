"""Auditoría independiente con dos controles de luz adicionales por escena."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
from hashlib import sha256
import numpy as np
import banco26, sensores26,observar26,campo26,referencia26,respuesta26,espectral26

SPLIT='auditoria'
SEED=26057
N=120
BASE=banco26.envelope


def design():
    banco26.SPLITS[SPLIT]=SEED,N
    rng=np.random.default_rng(26058)
    cams=np.resize(['curva','variable','auto','calida','desconocida','fija'],N)
    rng.shuffle(cams)
    for r in banco26.scenes(SPLIT):
        if r['variant']=='limpio':
            strength=float(rng.uniform(.72,1.))
            shape=float(rng.uniform(.7,1.92)) if rng.random()<.8 else 0.
            stress=bool(rng.integers(2))
        r['cfg']['shape']=shape
        r.update(camera=str(cams[r['group']]),stress=stress,strength=strength)
        yield r
        if r['variant']=='nuloLento':
            for name in ('nuloRebote','nuloFijo'):
                key=sha256((r['key']+'/'+name).encode()).hexdigest()[:20]
                yield dict(r,key=key,variant=name,gloss=None)


def light(t,row):
    if row['variant']=='nuloRebote':
        u=max(0.,t)
        return 0.,.72*np.exp(-u/2.5)+.36*np.exp(-((u-3.4)/1.3)**2),.5*np.exp(-u/4.3)
    if row['variant']=='nuloFijo':
        return 0.,.57,0.
    return BASE(t,row)


def render(job):
    saved=banco26.envelope
    banco26.envelope=light
    try:
        return sensores26.render(job)
    finally:
        banco26.envelope=saved


def make(w):
    folder=w/SPLIT/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design():
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(7) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render,((folder,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)


if __name__=='__main__':
    w,a,b=map(Path,sys.argv[1:4])
    make(w)
    observar26.collect(w,a,SPLIT,12*N,False)
    campo26.cache(w,SPLIT)
    referencia26.generate(w/SPLIT,b)
    respuesta26.generate(w,a,b,SPLIT)
    espectral26.cache(w,SPLIT)
