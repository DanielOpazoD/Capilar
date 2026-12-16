"""Entrenamiento adicional con variación de la fuente a T90 constante."""
from pathlib import Path
import json
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import banco26
import observar26
import campo26

SPLIT = 'luces'
N = 320
SEED = 26043


def design():
    banco26.SPLITS[SPLIT] = SEED,N
    rng = np.random.default_rng(26044)
    for r in banco26.scenes(SPLIT):
        if r['variant'] not in ('limpio','rapido','lento','mixto','igual'):
            continue
        if r['variant']=='limpio':
            stress = bool(rng.integers(2))
            strength = float(rng.uniform(.66,1.0))
            shape = float(rng.uniform(.69,1.83)) if stress else r['cfg']['shape']
            # Añadir una fuente de duración independiente intermedia.
            medium = float(rng.uniform(2.,5.8))
        r.update(stress=stress,strength=strength)
        r['cfg']['shape'] = shape
        if r['variant']=='igual':
            r.update(variant='medio',gloss=medium)
        yield r


def make(root):
    clips = root/SPLIT/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    jobs = {}
    for row in design():
        jobs.setdefault(row['group'],[]).append(row)
    with ProcessPoolExecutor(7) as pool,(clips.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(banco26.render,((clips,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)


if __name__=='__main__':
    w,a = map(Path,sys.argv[1:3])
    make(w)
    observar26.collect(w,a,SPLIT,5*N,False)
    campo26.cache(w,SPLIT)
