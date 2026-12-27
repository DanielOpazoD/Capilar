"""Simulador de intervención. Se conserva el generador 3D de 25 y los sensores de 26."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys
import numpy as np
import banco25
import banco26
import sensores26
import observar26
from fisica import remaining

SETS={'estudio':(27110,420,3),'margen':(27120,144,2),'examen':(27130,300,7),'interferencia':(27140,96,6)}
PROFILES=['auto','fija','calida','desconocida','variable','curva']


def design(split):
    seed,n,_=SETS[split]
    rng=np.random.default_rng(seed+1)
    banco26.SPLITS[split]=seed,n
    cams=np.resize(PROFILES,n)
    rng.shuffle(cams)
    btimes=np.linspace(.85,7.55,n)+rng.uniform(-.055,.055,n)
    rng.shuffle(btimes)
    for row in banco26.scenes(split):
        if row['variant']!='limpio':
            continue
        i=row['group']
        a,b=row['cfg']['t90'],float(btimes[i])
        shape=0. if rng.random()<.2 else float(rng.uniform(.72,1.86))
        base=dict(row,rate=float(rng.uniform(1.04,1.37)),camera=str(cams[i]),matched=i%2==0,
                  stress=bool(rng.integers(2)),strength=float(rng.uniform(.69,1.)))
        variants=[('ab',a,b),('ba',b,a),('limpio',a,None),('igual',a,a),
                  ('ceroA',a,a),('ceroB',b,b),('ceroLocal',b,b)]
        if split=='estudio':
            variants=[variants[0],variants[1 if i%4 else 2],variants[4+i%3]]
        if split=='margen':
            variants=[variants[0],variants[4+i%3]]
        for j,(tag,duration,gloss) in enumerate(variants):
            key=sha256(f'd27/{seed}/{i}/{j}'.encode()).hexdigest()[:20]
            yield dict(base,key=key,variant=tag,control=tag.startswith('cero'),gloss=gloss,
                       noiseSeed=seed*100000+i*10+j,cfg=dict(row['cfg'],shape=shape,t90=duration))


def light(t,r):
    u=max(0.,t)
    c=r['cfg']
    b=0. if r['control'] else r['strength']*float(remaining(u,c['t90'],c['shape']))
    d=r['gloss']
    if d is None:
        return b,0.,0.
    g=float(remaining(u,d,c['shape'] if r['matched'] or r['variant']=='igual' else 1.))
    return b,g,0.


def render(job):
    # El control localizado sólo varía la distribución especular. No hay blanqueo.
    noise=iter(r['noiseSeed'] for r in job[1])
    def camera(profile,fps,seed):
        sensor=sensores26.Sensor(profile,fps,seed)
        sensor.rng=np.random.default_rng(next(noise))
        return sensor
    old=banco25.Sensor,banco26.envelope
    banco25.Sensor,banco26.envelope=camera,light
    try:
        return banco26.render(job)
    finally:
        banco25.Sensor,banco26.envelope=old


def make(root,split):
    folder=root/split/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design(split):
        local=r['variant']=='ceroLocal'
        if local:
            # Una luz pequeña en la punta, casi invisible en la falange.
            r['source']=dict(r['source'],x=.02,y=-.01,rough=.085,level=.55)
        jobs.setdefault((r['group'],local),[]).append(r)
    with ProcessPoolExecutor(8) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render,((folder,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)


if __name__=='__main__':
    root,a=map(Path,sys.argv[1:3])
    for s in sys.argv[3:]:
        make(root,s)
        _,n,m=SETS[s]
        observar26.collect(root,a,s,n*m,False)
