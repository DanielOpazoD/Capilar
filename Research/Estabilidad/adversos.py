"""Prueba externa al ajuste. Pares de cortes, ruido, deriva y retirada entre cuadros."""
from pathlib import Path
import csv
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Precision'))
import manos

def mixture(x):
    return .84*math.exp(-x)+.16*math.exp(-x/5)

def solve():
    lo,hi=0.,20.
    for _ in range(64):
        mid=(lo+hi)/2
        if mixture(mid)>.1:
            lo=mid
        else:
            hi=mid
    return (lo+hi)/2

RATE=solve()
assert abs(mixture(RATE)-.1)<1e-10

class Stress:
    def __init__(self,seed):
        self.rng=np.random.default_rng(seed+457923)
        self.phase=self.rng.uniform(.05,.95)
        self.sign=1 if seed%2 else -1
        self.wave=self.rng.uniform(0,2*math.pi)
    def recovery(self,x):
        return mixture(x*RATE)
    def capture(self,image,t):
        direction=self.sign*math.tanh((t-3)*.75)
        exposure=1+.015*direction+.005*math.sin(t*2.4+self.wave)
        white=np.array([1+.009*direction,1,1-.012*direction],dtype='f')
        noise=self.rng.standard_normal((*image.shape[:2],1),dtype=np.float32)
        return image*exposure*white+noise*.85

def render(job):
    i,scene,k,look,T,tail,tag=job
    seed=188358431+scene*7187
    stress=Stress(seed)
    a=('adversos',i,k,seed,look,scene%5==0)
    row=manos.render(a,duration=T,tail=tail,stress=stress)
    return dict(row,ccw=0,serie=tag,phase=stress.phase,pair=scene)

def main():
    d=Path('build')
    (d/'adversos').mkdir(exist_ok=False,parents=True)
    tasks=[]
    # Mismos parámetros y ruido hasta el corte. La codificación es independiente.
    for i,T in enumerate([.6,1.2,2.5,3.5,5.,6.]):
        for j,k in enumerate(['basal','tres_dedos','dedo_derecha','retirada_gradual']):
            for look in ['sin_guante','azul','gris','blanco','negro']:
                for tail,tag in [(0,'corto'),(1.5*T,'largo')]:
                    tasks.append((len(tasks),4*i+j,k,look,T,tail,tag))
    for i in range(8):
        for j,k in enumerate(['sin_palidez','flash_color','doble_flash','desincronizado',
                              'doble_asimetrico','vecino_cambia','otro_dedo','luz_puntual']):
            for look in ['sin_guante','azul','gris','blanco','negro']:
                tasks.append((len(tasks),24+8*i+j,k,look,None,None,'control'))
    with ProcessPoolExecutor(int(os.environ.get('THREADS',5))) as pool:
        rows=list(pool.map(render,tasks))
    assert len(rows)==560
    with (d/'adversos.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)

if __name__=='__main__':
    main()
