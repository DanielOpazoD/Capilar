"""Segunda cohorte sin usos en el entrenamiento de la red temporal."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys
import json
import numpy as np
import banco26
import observar26
import campo26


def design(split):
    seed,n = {'contraste':(26036,144),'umbral':(26037,120)}[split]
    banco26.SPLITS[split] = seed,n
    for r in banco26.scenes(split):
        i = r['group']
        if split=='contraste':
            # Dos pares idénticos salvo por la presencia de sangre.
            if r['variant'] not in ('mixto','nuloMixto','lento','nuloLento'):
                continue
        elif r['variant'] not in ('nuloMixto','nuloLento','nuloRapido'):
            continue
        r['stress'] = i%2==0
        r['strength'] = .8+.2*(i%7)/6
        yield r


def make(root,split):
    clips = root/split/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    jobs = {}
    for row in design(split):
        jobs.setdefault(row['group'],[]).append(row)
    with ProcessPoolExecutor(7) as pool,(clips.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(banco26.render,((clips,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)


if __name__=='__main__':
    w,prev = map(Path,sys.argv[1:3])
    for s,n in [('contraste',576),('umbral',360)]:
        make(w,s)
        observar26.collect(w,prev,s,n,False)
        campo26.cache(w,s)
