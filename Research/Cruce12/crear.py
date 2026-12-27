"""Misma toma y marcas de tiempo en original, H.264 CRF 18 y H.264 CRF 26."""
import csv
from concurrent.futures import ProcessPoolExecutor
import os
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Optica11.escenas import design, render
from Research.Optica11.recompresion import recode
from Research.Cobertura.evaluar import require

STRATA={'general':240,'lateral':240,'corte':80,'control':200,'luz':200}
VARIANTS=('original','original-crf18','original-crf26')


def plan():
    pool=design('contraste')
    rng=random.Random(150120011)
    take=[]
    for group,n in STRATA.items():
        for bare in (False,True):
            for slow in ([False,True] if group=='general' else [None]):
                subset=[task for task in pool if task[2]==group and
                    (task[6]=='sin_guante')==bare and
                    (slow is None or (task[10]>=5)==slow)]
                take.extend(rng.sample(subset,n//(4 if group=='general' else 2)))
    rng.shuffle(take)
    require(len(take)==len({r[3] for r in take})==960,'Diseño incompleto')
    prior={r[3] for g in ['prueba','replica'] for r in design(g)}
    require(all(r[3] not in prior for r in take),'Semilla repetida')
    return [('original',i,*task[2:]) for i,task in enumerate(take)]


def make(task):
    row=render(task)
    for q in [18,26]:
        recode(('original',row['id'],q))
    return row


def generate(tasks):
    for name in VARIANTS:
        Path('build',name).mkdir(parents=True,exist_ok=False)
    rows=[]
    with ProcessPoolExecutor(int(os.getenv('THREADS',6))) as pool:
        for row in pool.map(make,tasks):
            rows.append(row)
            if len(rows)%40==0:
                print('series',len(rows),flush=True)
    for name in VARIANTS:
        with Path('build',name+'.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)


if __name__=='__main__':
    generate(plan())
