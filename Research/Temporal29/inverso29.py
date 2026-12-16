"""Prueba externa de contexto. El T90 físico es independiente de la velocidad ambiental."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys
import numpy as np

import banco29
import observar26

SPLIT='inverso'
CONFIG=(29231,120,8)
TIMES=((1.,5.75),(6.,7.55),(8.,10.))
TEMPO=(.70,1.35)
ORIGINAL=banco29.envelope


def register():
    banco29.SETS[SPLIT]=CONFIG
    banco29.register()


def design():
    register()
    seed,n,m=CONFIG
    rng=np.random.default_rng(seed+77)
    for row in banco29.design(SPLIT):
        if row['variant']!='luz0':
            continue
        i=row['group']
        t=[float(rng.uniform(lo,hi)) for lo,hi in TIMES]
        for j,tempo in enumerate(TEMPO):
            for k in range(4):
                key=sha256(f'inverso/{seed}/{i}/{j}/{k}'.encode()).hexdigest()[:20]
                yield dict(row,variant=('pausado','rapido')[j]+str(k),slot=k,tempo=tempo,
                           rate=row['rate']*tempo,stress=False,control=k==3,key=key,
                           noiseSeed=seed*100000+10*i+4*j+k,cfg=dict(row['cfg'],t90=t[k%3]))


def envelope(t,row):
    # El dedo del operador y la cámara mantienen su reloj de adquisición.
    # Sólo se acelera o frena el foco y el movimiento del dedo examinado.
    b=0. if row['control'] else row['strength']*banco29.deficit(t,row)
    _,a,c=ORIGINAL(t*row['tempo'],row)
    return b,a,c


def render(job):
    banco29.envelope=envelope
    try:
        return banco29.render(job)
    finally:
        banco29.envelope=ORIGINAL


def generate(g):
    clips=g/SPLIT/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design():
        jobs.setdefault((r['group'],r['tempo']),[]).append(r)
    with ProcessPoolExecutor(7) as pool,(clips.parent/'truth.jsonl').open('x') as f:
        for group in pool.map(render,((clips,v) for v in jobs.values())):
            for r in group:
                print(json.dumps(r),file=f,flush=True)
    print('Generado',SPLIT,flush=True)


if __name__=='__main__':
    g,h=map(Path,sys.argv[1:3])
    register()
    if sys.argv[3]=='video':
        generate(g)
    elif sys.argv[3] in ('cache','seguir'):
        observar26.collect(g,h.parent/'r24',SPLIT,CONFIG[1]*CONFIG[2],sys.argv[3]=='seguir')
    elif sys.argv[3]=='leer':
        from preparar29 import run
        run(g,h,SPLIT)
    else:
        raise ValueError('Modo desconocido')
