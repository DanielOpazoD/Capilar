"""Lotes de evaluación. Las etiquetas nunca entran en el motor."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import csv
import math
import os
import sys

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'Precision'))
import manos

class Capture:
    def __init__(self, seed, family, light):
        rng = np.random.default_rng(seed+824)
        self.phase = rng.uniform(.03, .97)
        self.family = family
        self.light = light
        self.shape = rng.uniform(.85, 1.75)
        self.slow = rng.uniform(3, 7)
        self.frac = rng.uniform(.11, .24)
        self.wave = rng.uniform(0, 2*math.pi)
        self.sign = rng.choice([-1, 1])
        self.limit = rng.uniform(1.0, 1.025)
        self.noise = np.random.default_rng(seed+1503)
        lo, hi = 0., 50.
        for _ in range(64):
            m = (lo+hi)/2
            if self.mixture(m)>.10: lo=m
            else: hi=m
        self.k = hi
        assert abs(self.recovery(1)-.1)<1e-8

    def mixture(self,x):
        return (1-self.frac)*math.exp(-x) + self.frac*math.exp(-x/self.slow)

    def recovery(self,x):
        if self.family=='mixta': return self.mixture(x*self.k)
        if self.family=='racional': return 1/(1+9*x**(self.shape+1))
        return 10**(-x**self.shape)

    def capture(self, image, t):
        if self.light=='fija': return image
        # Las perturbaciones de cámara no tienen acceso al tiempo de retirada.
        drift = self.sign*math.tanh((t-4)/1.85)
        osc = math.sin(2.9*t+self.wave)
        if self.light=='exposicion':
            scale=1+.022*drift+.009*osc
        else:
            scale=np.array([1+.022*drift,1+.009*osc,1-.016*drift],dtype='f')
        grain=self.noise.standard_normal((*image.shape[:2],1),dtype=np.float32)
        return self.limit*image*scale+grain*.75

def render(item):
    number,scene,site,operator,T,family,light,seconds,tag=item
    seed=458905433+7919*scene
    effect=Capture(seed,family,light)
    row=manos.render(('contextos',number,site,seed,operator,scene%5==2),
                     duration=T,tail=0,recording=seconds,stress=effect)
    return dict(row,familia=family,luz=light,registro=tag,phase=effect.phase)

def main():
    build=Path('build')
    (build/'contextos').mkdir(parents=True,exist_ok=False)
    tasks=[]
    operators=['sin_guante','azul','gris','blanco','negro']
    lights=['fija','exposicion','balance']
    sites=['basal','tres_dedos','dedo_derecha','retirada_gradual','oscuro']
    scene=0
    for i,family in enumerate(['simple','mixta','racional']):
        for j,light in enumerate(lights):
            for n,T in enumerate([.85,1.4,2.2,3.2,4.5]):
                for repeat in range(2):
                    site=sites[(n+i+j+2*repeat)%len(sites)]
                    for operator in operators:
                        for seconds,tag in [(T,'corte'),(max(10,3*T),'completo')]:
                            tasks.append((len(tasks),scene,site,operator,T,family,light,seconds,tag))
                    scene+=1
    for site in ['sin_palidez','doble_flash','flash_color','doble_asimetrico',
                 'dos_dedos','desincronizado','vecino_cambia','otro_dedo','luz_puntual','una_dorsal']:
        for j,light in enumerate(lights):
            for seconds in (3.7,10):
                for operator in operators:
                    tasks.append((len(tasks),scene,site,operator,None,'control',light,seconds,'control'))
                scene+=1
    assert len(tasks)==1200 and scene==150
    with ProcessPoolExecutor(int(os.getenv('THREADS',5))) as pool:
        rows=list(pool.map(render,tasks))
    with (build/'contextos.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
if __name__=='__main__':main()
