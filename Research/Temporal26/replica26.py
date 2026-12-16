"""Réplica nueva de 96 escenas. Hay 48 con una cámara adicional y movimiento irregular."""
from pathlib import Path
import sys
import numpy as np
import banco25
import banco26
import observar26
import campo26
import referencia26

SPLIT = 'replica'
SEED = 26041
N = 96
PHYSICAL = banco25.Sensor


class Drift(PHYSICAL):
    """Cambia la ganancia de blanco en tiempo de sensor, independiente de ambos T90."""
    def __init__(self,profile,fps,seed):
        self.drift = profile=='variable'
        self.frame_number = 0
        self.phase = seed%31/10
        super().__init__('desconocida' if self.drift else profile,fps,seed)

    def frame(self,radiance):
        if self.drift:
            angle = self.frame_number/self.fps*.89+self.phase
            self.frame_number += 1
            radiance = radiance*(1+np.float32(.048*np.sin(angle))*np.array([1.,-.12,-.78],'f'))
        return super().frame(radiance)


def render(job):
    saved = banco25.Sensor
    banco25.Sensor = Drift
    try:
        return banco26.render(job)
    finally:
        banco25.Sensor = saved


def design():
    banco26.SPLITS[SPLIT] = SEED,N
    for row in banco26.scenes(SPLIT):
        if row['group']%2:
            row['camera'] = 'variable'
            row['stress'] = True
            row['strength'] = .72+.28*((row['group']//2)%11)/10
        yield row


def make(root):
    import json
    from concurrent.futures import ProcessPoolExecutor
    clips = root/SPLIT/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    jobs = {}
    for row in design():
        jobs.setdefault(row['group'],[]).append(row)
    with ProcessPoolExecutor(7) as pool,(clips.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render,((clips,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)


if __name__=='__main__':
    w,a,b = map(Path,sys.argv[1:4])
    make(w)
    observar26.collect(w,a,SPLIT,10*N,False)
    campo26.cache(w,SPLIT)
    referencia26.generate(w/SPLIT,b)
