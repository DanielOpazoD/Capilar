"""Ensayo de relojes intercambiados. El ruido de cada sensor se sortea por vídeo."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
import numpy as np
import sys
import json
import banco25,banco26,sensores26,observar26,campo26,espectral26,referencia26,respuesta26
from fisica import remaining

N=336
SEED=26061
SPLIT='cruzados'
VARIANTS=('ab','ba','ceroA','ceroB','limpio')


def design():
    rng=np.random.default_rng(SEED+1)
    banco26.SPLITS[SPLIT]=SEED,N
    profile=np.resize(['auto','fija','variable','curva','calida','desconocida'],N)
    rng.shuffle(profile)
    # Dos tiempos uniformes estratificados, reordenados de forma independiente.
    alternate=np.linspace(.85,7.55,N)+rng.uniform(-.05,.05,N)
    rng.shuffle(alternate)
    for row in banco26.scenes(SPLIT):
        if row['variant']!='limpio':
            continue
        i=row['group']
        a,b=row['cfg']['t90'],float(alternate[i])
        group=dict(row,camera=str(profile[i]),rate=float(rng.uniform(1.04,1.32)),
                   strength=float(rng.uniform(.72,1.)),stress=bool(rng.integers(2)),matched=i%2==0)
        shape=float(rng.choice([0.,.83,1.35,1.72]))
        for j,(name,t,d) in enumerate(zip(VARIANTS,(a,b,a,b,a),(b,a,a,b,None))):
            key=sha256(f'cross/{SEED}/{i}/{j}'.encode()).hexdigest()[:20]
            yield dict(group,key=key,variant=name,control=name.startswith('cero'),gloss=d,
                       noiseSeed=SEED*100000+i*10+j,cfg=dict(row['cfg'],t90=t,shape=shape))


def light(t,row):
    u=max(t,0.)
    c=row['cfg']
    b=0. if row['control'] else row['strength']*float(remaining(u,c['t90'],c['shape']))
    d=row['gloss']
    g=0. if d is None else float(remaining(u,d,c['shape'] if row['matched'] else 1.))
    return b,g,0.


def render(job):
    sensors=iter(r['noiseSeed'] for r in job[1])
    def camera(profile,fps,seed):
        # Mantener la misma fase de deriva, duración de la exposición y óptica.
        # Cambiar sólo la realización de ruido, independientemente del rótulo.
        s=sensores26.Sensor(profile,fps,seed)
        s.rng=np.random.default_rng(next(sensors))
        return s
    previous=banco25.Sensor,banco26.envelope
    banco25.Sensor,banco26.envelope=camera,light
    try:
        return banco26.render(job)
    finally:
        banco25.Sensor,banco26.envelope=previous


def make(w):
    folder=w/SPLIT/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for row in design():
        jobs.setdefault(row['group'],[]).append(row)
    with ProcessPoolExecutor(8) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render,((folder,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)


if __name__=='__main__':
    w,a,b=map(Path,sys.argv[1:4])
    make(w)
    observar26.collect(w,a,SPLIT,N*5,False)
    campo26.cache(w,SPLIT)
    referencia26.generate(w/SPLIT,b)
    respuesta26.generate(w,a,b,SPLIT)
    espectral26.cache(w,SPLIT)
