"""El tiempo del brillo es independiente del T90. Misma cámara en cada familia."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import time
from unittest.mock import patch
import numpy as np
from scipy.optimize import brentq
from banco43 import BANKS,cases,curve,baseline,Scene,save

ROOT = Path(__file__).resolve().parents[2]/'build/r44'
IDS = {name:range(start,start+n) for name,start,n in (
    ('escuela',1440001,640),('desarrollo',1441001,144),('calibracion',1442001,96),
    ('breves',1443001,180),('mixto',1444001,180))}
TICKS = (7,8,9,10,11,12,13)


class Independent(Scene):
    def light(self,r,t,w):
        # Hasta 43 "duration" fijaba a la vez la escala del tejido y la del destello.
        return super().light(dict(r,duration=r['light_seconds']),t,w)


def design(name,seed):
    ids = IDS[name]
    assert seed in ids
    i = seed-ids.start
    rng = np.random.default_rng([44717,seed])
    j = int(np.random.default_rng(ids.start+435).permutation(len(ids))[i])
    with patch.dict(BANKS,examen=ids):
        rows = list(cases('examen',seed))
    lamp = float(np.random.default_rng([440125,seed]).uniform(1.4,9.2))
    train = name=='escuela'
    if name!='mixto':
        s = rows[0]
        if name in ('breves','calibracion'):
            t = float(rng.uniform(1.+j%3,2.+j%3))
        elif j%5==4:
            t = float(rng.uniform(4.5,15.))
        else:
            t = float(rng.uniform(.85,4.5))
        if train:
            fps = int(rng.choice([20,24]))
            s.update(width=int(rng.choice([108,144],p=[.76,.24])),fps=fps,start=round(s['start']*fps)/fps)
        seconds = 14 if train else 18
        s.update(length=seconds-s['start'],duration=t,alt=bool(j%4==1 and not train),common=False,
                 noise=440000000+seed)
        floor = float(rng.uniform(.105,.39)) if train else (.11,.12,.15,.20,.30)[(j//3)%5]
        stop = brentq(lambda u:float(baseline(u,s))-floor,0.,t)
        groups = ['normal','parcial']
        if not train or j%3==0:
            groups.append('control')
        rows = [dict(s,group=g,level=floor,stop=stop,T=t if g=='normal' else None) for g in groups]
    for row in rows:
        r = dict(row,key=sha256(f"44/{seed}/{row['group']}".encode()).hexdigest()[:24],
                 light_seconds=lamp)
        if r['T']:
            assert abs(curve(r['T'],r)-.1)<1.e-6 and curve(r['T']-.01,r)>.1
        yield r


def samples(name):
    for seed in IDS[name]:
        yield from json.loads((ROOT/name/'manos'/f'{seed}.json').read_text())


def render(pair):
    name,seed = pair
    base = ROOT/name
    path = base/'manos'/f'{seed}.json'
    if not path.exists():
        spec = list(design(name,seed))
        scene = Independent(spec[0])
        save(path,[scene.render(r,base/'clips') for r in spec])


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for name in sys.argv[1:]:
            start = time.monotonic()
            for k in ('manos','clips'):
                (ROOT/name/k).mkdir(parents=True,exist_ok=True)
            for i,_ in enumerate(pool.map(render,((name,s) for s in IDS[name])),1):
                if i%20==0 or i==len(IDS[name]):
                    print(name,i,len(IDS[name]),round(time.monotonic()-start,1),flush=True)
