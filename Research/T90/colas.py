"""Prueba de estrés pareada. Solo maniobras, sin retocar el detector."""
import csv
from concurrent.futures import ProcessPoolExecutor
import os
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Precision'))
import manos

def render(job):
    i,scene,kind,appearance,t,tail,tag=job
    row=manos.render(('colas',i,kind,94286153+5179*scene,appearance,scene%4==3),
                     duration=t,tail=tail)
    return dict(row,ccw=0,cola=tag,cola_s=tail)

def main():
    base=Path('build')
    (base/'colas').mkdir(parents=True,exist_ok=False)
    tasks=[]
    for j,t in enumerate([0.6,1.2,2.5,3.0,5.0,8.0]):
        for k,kind in enumerate(['basal','tres_dedos','dedo_derecha','retirada_gradual']):
            for a in ['sin_guante','azul','gris','blanco','negro']:
                for tail,tag in [(0,'corte'),(.33,'033'),(1.5*t,'1.5T')]:
                    tasks.append((len(tasks),4*j+k,kind,a,t,tail,tag))
    with ProcessPoolExecutor(int(os.environ.get('THREADS',5))) as pool:
        rows=list(pool.map(render,tasks))
    with (base/'colas.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    assert len(rows)==360

if __name__=='__main__':
    main()
