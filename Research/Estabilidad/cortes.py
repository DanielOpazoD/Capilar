"""Ensayo final de grabación incompleta con el motor ya fijado."""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os
from confirmacion import Mixed,simulator

def render(job):
    i,scene,kind,look,target,seconds=job
    seed=378516203+scene*6029
    model=Mixed(seed,.18 if scene%3 else .25, 4.5 if scene%4<2 else 6.5)
    model.sign=1 if (scene//3)%2 else -1
    args=('cortes',i,kind,seed,look,scene%5==1)
    row=simulator.manos.render(args,duration=target,tail=0,recording=seconds,stress=model)
    return dict(row,ccw=0,phase=model.phase)

def main():
    base=Path('build')
    (base/'cortes').mkdir(parents=True,exist_ok=False)
    tasks=[]
    looks=['sin_guante','azul','gris','blanco','negro']
    for j,t in enumerate([1.2,2.,2.8,3.5,4.,5.5]):
        for k,kind in enumerate(['basal','tres_dedos','dedo_derecha','retirada_gradual']):
            for look in looks:
                tasks.append((len(tasks),4*j+k,kind,look,t,t))
    for j in range(2):
        for k,kind in enumerate(['sin_palidez','flash_color','doble_flash','desincronizado',
                                 'doble_asimetrico','vecino_cambia','otro_dedo','luz_puntual']):
            for look in looks:
                tasks.append((len(tasks),24+8*j+k,kind,look,None,4+j))
    with ProcessPoolExecutor(int(os.environ.get('THREADS',5))) as pool:
        rows=list(pool.map(render,tasks))
    assert len(rows)==200
    with (base/'cortes.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0])
        out.writeheader()
        out.writerows(rows)

if __name__=='__main__':
    main()
