"""Prueba de generalización a una nueva respuesta de cámara, con semillas propias."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import cv2 as cv
import numpy as np
import banco25
import banco26
import replica26
import observar26
import campo26
import referencia26
import respuesta26

SPLIT='sensores'
SEED=26053
N=96


class Sensor(replica26.Drift):
    def __init__(self,profile,fps,seed):
        self.film=profile=='curva'
        super().__init__('auto' if self.film else profile,fps,seed)
        if self.film:
            self.crf=25
            self.strength=.47+.29*((seed%17)/16)

    def frame(self,radiance):
        if self.film:
            # Antes de medir la exposición se aplica una curva suave,
            # dependiente de la luminancia, y contaminación entre canales.
            m=np.array([[.94,.04,.02],[.035,.925,.04],[.06,.06,.88]],'f')
            raw=cv.transform(radiance,m)
            y=.24*raw[:,:,0]+.65*raw[:,:,1]+.11*raw[:,:,2]
            radiance=raw*(1.18/np.sqrt(1+2*self.strength*y+y*y))[:,:,None]
        frame=super().frame(radiance)
        if self.film:
            return np.rint(255*(frame.astype('f')/255.)**.915).astype('uint8')
        return frame


def design():
    banco26.SPLITS[SPLIT]=SEED,N
    rng=np.random.default_rng(26054)
    cameras=np.resize(['curva','variable','desconocida','auto'],N)
    rng.shuffle(cameras)
    for r in banco26.scenes(SPLIT):
        if r['variant']=='limpio':
            strength=float(rng.uniform(.70,1.))
            shape=float(rng.uniform(.70,1.84))
        r['cfg']['shape']=shape
        r.update(camera=str(cameras[r['group']]),stress=True,strength=strength)
        yield r


def render(job):
    saved=banco25.Sensor
    banco25.Sensor=Sensor
    try:
        return banco26.render(job)
    finally:
        banco25.Sensor=saved


def make(w):
    folder=w/SPLIT/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design():
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(7) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(render,((folder,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)


if __name__=='__main__':
    w,a,b=map(Path,sys.argv[1:4])
    make(w)
    observar26.collect(w,a,SPLIT,10*N,False)
    campo26.cache(w,SPLIT)
    referencia26.generate(w/SPLIT,b)
    respuesta26.generate(w,a,b,SPLIT)
