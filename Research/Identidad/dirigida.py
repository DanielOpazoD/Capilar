"""Escenas de varios dedos con contraste desigual. Análisis descriptivo aparte."""
from concurrent.futures import ProcessPoolExecutor
import csv
import os
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Identidad.contraste import Contrast, manos
from Research.Identidad.generar import LOOKS


def design():
    rng=random.Random(13525707)
    cases=[]
    for n,site,interval in [(720,None,(5.1,7.5)),(240,None,(1,4)),
                            (240,'doble_flash',None),(80,'dos_dedos',None)]:
        sites=[site]*n if site else ['vecino','tres_dedos','dedo_derecha','doble_campo']*(n//4)
        looks=list(LOOKS)*(n//10)
        rng.shuffle(sites)
        rng.shuffle(looks)
        for scene,look in zip(sites,looks):
            duration=rng.uniform(*interval) if interval else None
            cases.append((scene,look,duration,rng.uniform(.04,.14)))
    rng.shuffle(cases)
    return list(enumerate(cases))


def render(task,group='dirigida',base=1308134729):
    i,(scene,look,duration,lag)=task
    seed=base+2857*i
    effect=Contrast(seed,'simple','fija',False,False)
    effect.uneven=True
    effect.shape=1.45
    effect.lag=lag
    effect.encoding=lambda hz,_:['-crf','6','-g',str(max(1,hz//2))]
    row=manos.render((group,i,scene,seed,look,False),duration=duration,
                     tail=0,stress=effect,recording=max(15,3.6*(duration or 0)),rest_time=1.5)
    return dict(row,phase=effect.phase,registro='completo' if duration else 'control',
                calidad='minima_compresion',luz='fija',familia='simple')


if __name__=='__main__':
    Path('build/dirigida').mkdir(exist_ok=False,parents=True)
    with ProcessPoolExecutor(int(os.getenv('THREADS',5))) as pool:
        rows=[]
        for row in pool.map(render,design()):
            rows.append(row)
            if len(rows)%100==0: print('dirigida',len(rows),flush=True)
    with Path('build/dirigida.csv').open('w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print('dirigida',len(rows),'vídeos',flush=True)
