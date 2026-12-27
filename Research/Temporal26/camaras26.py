"""Examen pareado. La única intervención es la deriva de balance de blancos."""
from pathlib import Path
import sys
import json
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import banco26
import replica26
import campo26
import observar26
import referencia26

SPLIT='camaras'
N=80
SEED=26047
VARIANTS=('rapido','lento','igual','mixto','nuloRapido','nuloLento','nuloMixto')


def design():
    banco26.SPLITS[SPLIT]=SEED,N
    for row in banco26.scenes(SPLIT):
        if row['variant'] not in VARIANTS:
            continue
        row.update(stress=True,strength=.70+.3*(row['group']%13)/12)
        for camera in ('desconocida','variable'):
            key=sha256((row['key']+'/'+camera).encode()).hexdigest()[:20]
            yield dict(row,camera=camera,key=key)


def make(root):
    clips=root/SPLIT/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    jobs={}
    for row in design():
        jobs.setdefault((row['group'],row['camera']),[]).append(row)
    with ProcessPoolExecutor(7) as pool,(clips.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(replica26.render,((clips,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)


if __name__=='__main__':
    w,a,b=map(Path,sys.argv[1:4])
    make(w)
    observar26.collect(w,a,SPLIT,2*N*len(VARIANTS),False)
    campo26.cache(w,SPLIT)
    referencia26.generate(w/SPLIT,b)
