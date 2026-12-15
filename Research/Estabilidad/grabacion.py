"""Comparación emparejada con la guía de captura. Motor congelado."""
import csv
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys
import os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Precision'))
import manos

def render(job):
    i,scene,kind,look,target,seconds,mode=job
    args=('grabacion',i,kind,218420571+5783*scene,look,False)
    row=manos.render(args,duration=target,tail=0,rest_time=1.5,recording=seconds)
    return dict(row,ccw=0,serie=mode,grabado=seconds)

def main():
    base=Path('build')
    (base/'grabacion').mkdir(parents=True,exist_ok=False)
    tasks=[]
    for j,t in enumerate([1.,2.,3.,5.]):
        for k,kind in enumerate(['basal','tres_dedos','dedo_derecha','retirada_gradual']):
            for a in ['sin_guante','azul','gris','blanco','negro']:
                for end,mode in [(1.5*t,'breve'),(15 if t==5 else 10,'guia')]:
                    tasks.append((len(tasks),4*j+k,kind,a,t,end,mode))
    for j in range(3):
        for k,kind in enumerate(['sin_palidez','flash_color','desincronizado','doble_asimetrico']):
            for a in ['sin_guante','azul','gris','blanco','negro']:
                tasks.append((len(tasks),16+4*j+k,kind,a,None,10,'controles'))
    with ProcessPoolExecutor(int(os.environ.get('THREADS',5))) as pool:
        rows=list(pool.map(render,tasks))
    with (base/'grabacion.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0])
        out.writeheader()
        out.writerows(rows)
if __name__=='__main__':
    main()
