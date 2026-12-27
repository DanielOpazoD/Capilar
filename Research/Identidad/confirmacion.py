"""Prueba reservada después del segundo fallo. Dos estratos, dos motores ciegos."""
from concurrent.futures import ProcessPoolExecutor
import csv
import os
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Identidad import dirigida, generar


def design():
    rng=random.Random(1542787418)
    cases=[('general',t[2:]) for t in generar.design('confirmacion')]
    for interval in [(1,4),(5.1,7.5)]:
        looks=list(generar.LOOKS)*15
        rng.shuffle(looks)
        for i,look in enumerate(looks):
            site=('vecino','tres_dedos','dedo_derecha','doble_campo')[i%4]
            cases.append(('lateral',(site,look,rng.uniform(*interval),rng.uniform(.04,.14))))
    rng.shuffle(cases)
    return list(enumerate(cases))


def render(task):
    i,(stratum,args)=task
    if stratum=='general':
        row=generar.render(('confirmacion',i,*args))
    else:
        row=dirigida.render((i,args),group='confirmacion',base=1926028463)
    return dict(row,estrato=stratum)


if __name__=='__main__':
    Path('build/confirmacion').mkdir(exist_ok=False,parents=True)
    with ProcessPoolExecutor(int(os.getenv('THREADS',5))) as pool:
        rows=[]
        for row in pool.map(render,design()):
            rows.append(row)
            if len(rows)%100==0: print('confirmacion',len(rows),flush=True)
    with Path('build/confirmacion.csv').open('w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
