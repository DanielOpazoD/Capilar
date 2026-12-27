"""Pares contrafactuales de entrenamiento, con y sin blanqueamiento."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import sys
import numpy as np
from banco24 import generate,PROFILES


def pairs():
    rng = np.random.default_rng(249413)
    for group in range(360):
        cfg = dict(seed=int(rng.integers(1,2**31)),yaw=float(rng.uniform(-46,46)),
                   pitch=float(rng.uniform(-15,15)),roll=float(rng.uniform(-9,9)),
                   pigment=float(rng.uniform(.015,.23)),sat=float(rng.uniform(.76,1)),
                   neighbor=bool(rng.integers(2)),glove=bool(rng.integers(2)),
                   shape=float(rng.choice([0.,.77,1.,1.2,1.63])),t90=float(rng.uniform(.72,7.85)),
                   fps=int(rng.choice([20,24,30])))
        duration = float(rng.uniform(.82,8.0)) if group%2 else cfg['t90']
        light = dict(intensity=float(rng.uniform(.06,.76)),
                     lx=float(rng.uniform(-.65,.65)),ly=float(rng.uniform(-.55,.16)),
                     rough=float(rng.uniform(.08,.29)),release=int(rng.integers(50,68)),
                     tint=float(rng.uniform(-.11,.11)),shift=float(rng.uniform(-.12,.12)),
                     law='gauss',duration=duration if group%9 else None)
        for control in [True,False]:
            key = sha256(f'train-{group}-{control}'.encode()).hexdigest()[:18]
            yield dict(key=key,group=group,camera=PROFILES[group%3],light=light,
                       cfg=dict(cfg,control=control))


if __name__=='__main__':
    folder = Path(sys.argv[1])/'pares'
    clips = folder/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(8) as pool,(folder/'truth.jsonl').open('x') as f:
        for row in pool.map(generate,((clips,r) for r in pairs())):
            print(json.dumps(row),file=f,flush=True)
