"""Vídeos nuevos. Cada escena positiva se prueba con las diez duraciones."""
from concurrent.futures import ProcessPoolExecutor
import csv
import math
import os
from pathlib import Path
import random
import sys

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Motores'))
from escenas import Capture, manos

DURATIONS=(.30,.8,1.30,1.96,2.08,2.95,3.08,4.5,5.75,8.)
SITES=('basal','tres_dedos','textura','dedo_derecha','oscuro','vecino','retirada_gradual','doble_campo')
LOOKS=('sin_guante','azul','sin_guante','gris','blanco','negro','sin_guante','azul')
LIGHTS=('fija','fija','balance','exposicion')
BAD=('flash_color','doble_flash','dos_manchas','luz_puntual','una_dorsal','dos_dedos',
     'sin_palidez','otro_dedo','vecino_cambia','enfrentados','desincronizado','doble_asimetrico')

class Experiment(Capture):
    def __init__(self,seed,family,light,weak,patchy):
        self.weak,self.patchy=weak,patchy
        super().__init__(seed,family,light)
        rng=np.random.default_rng(seed+73)
        self.lag=float(rng.uniform(.005,.30))
        self.motion=float(rng.uniform(.05,.55))
        self.start=float(rng.uniform(4,9))

    def prepare(self,lag,gain,x,y,positive):
        if positive and self.weak:
            gain*=.60
        if positive and self.patchy:
            # Variación de amplitud. Mantiene un T90 definido en todo el disco.
            gain*=1+.33*np.sin(5*x+1.5*y)[:,:,None]
        return self.lag,gain

    def recovery(self,x):
        if self.family=='potencia':
            # Componente tardía de cola larga sin suma de dos exponentes.
            return (1+(10**(1/1.65)-1)*x**self.shape)**(-1.65)
        return super().recovery(x)

    def capture(self,image,t):
        if self.light=='fija':return image
        # Desplazamiento subpíxel y cambio óptico sin conocer el instante de retirada.
        drift=math.tanh((t-self.start)/2.2)*self.sign
        osc=math.sin(1.3*t+self.wave)
        if self.light=='balance':
            scale=np.array([1+.022*drift,1+.006*osc,1-.017*drift],dtype='f')
        else:
            scale=1+.026*drift+.007*osc
        grain=self.noise.standard_normal((*image.shape[:2],1),dtype=np.float32)
        im=image*scale+grain*.85
        return manos.cv.warpAffine(im,np.float32([[1,0,self.motion*osc],[0,1,self.motion*drift]]),
                                   (im.shape[1],im.shape[0]),borderMode=manos.cv.BORDER_REPLICATE)

def render(task):
    name,index,seed,site,look,family,light,weak,patchy,T,seconds,tag=task
    effect=Experiment(seed,family,light,weak,patchy)
    if name in ('detalle','pareado'):
        # Repetición desde píxeles originales, nunca transcodificación.
        effect.encoding=lambda hz,default:['-crf','12','-g',str(max(1,hz//2))]
    row=manos.render((name,index,site,seed,look,False),duration=T,tail=0,recording=seconds,
                     rest_time=1.25,stress=effect)
    return dict(row,phase=effect.phase,familia=family,luz=light,debil=int(weak),
                parches=int(patchy),registro=tag,grabado=seconds)

def series(name):
    full=name in ('prueba','pareado')
    base=701903279 if full else 623002819
    rng=random.Random(base)
    tasks=[]
    def balanced(options,n):
        choices=list(options)*(n//len(options))
        assert len(choices)==n
        rng.shuffle(choices)
        return choices
    size=80 if full else 24
    def scenes(n):
        return zip(balanced(LOOKS,n),balanced(LIGHTS,n))
    configurations=zip(scenes(size),balanced(SITES,size),
                       balanced(('simple','simple','mixta','potencia'),size),
                       balanced((0,0,0,1),size),balanced((0,0,0,1),size))
    for i,((look,light),site,family,weak,patchy) in enumerate(configurations):
        for T in DURATIONS:
            conf=(base+i*7919,site,look,family,light,weak,patchy,T)
            tasks.append((*conf,24.1,'completo'))
            # El estrato de cortes tiene su propia distribución de duración.
            if i%5==0:tasks.append((*conf,.96*T,'corte'))
    n=600 if full else 120
    for j,((look,light),site) in enumerate(zip(scenes(n),balanced(BAD,n))):
        tag='asimetria' if site in ('desincronizado','doble_asimetrico') else 'control'
        tasks.append((base+(j+size)*7919,site,look,'control',light,0,0,None,
                      rng.choice((3.5,6,10,15,24.1)),tag))
    rng.shuffle(tasks)
    # Mantener el identificador ciego de la serie original. Se procesa
    # la primera mitad de escenas positivas y la primera mitad de controles.
    return [(name,i,*task) for i,task in enumerate(tasks)
            if name!='pareado' or (task[0]-base)//7919 in (*range(40),*range(80,380))]

if __name__=='__main__':
    name=sys.argv[1]
    assert name in ('desarrollo','prueba','detalle','pareado')
    build=Path('build')
    (build/name).mkdir(parents=True,exist_ok=False)
    tasks=series(name)
    with ProcessPoolExecutor(int(os.getenv('THREADS',6))) as pool:
        rows=[]
        for row in pool.map(render,tasks):
            rows.append(row)
            if len(rows)%80==0:print(name,len(rows),flush=True)
    with (build/(name+'.csv')).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(name,len(rows),'fin')
