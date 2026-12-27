"""Las 64 bases del diagnóstico de duración. Solo para desarrollo y regresión."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import csv, os, random, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Optica11.escenas import render
from Research.Sesgo13.escenas import plan
from Research.Cobertura.evaluar import MULTIPLE

def design():
    rng = random.Random(2026121501)
    rows = []
    old = {t[3] for name in ('prueba','replica','cierre') for t in plan(name)}
    seeds = rng.sample(range(2000000000,2100000000),64)
    assert not old.intersection(seeds)
    for multi, scenes in enumerate([('basal','oscuro','textura','retirada_gradual'),
                                    ('vecino','doble_campo','dedo_derecha','tres_dedos')]):
        for glove in range(2):
            for site,scene in enumerate(scenes):
                assert (scene in MULTIPLE) == bool(multi)
                for j in range(4):
                    # Cuadrados latinos ortogonales en cada bloque 4 x 4.
                    base=len(rows)//8
                    light=('fija','exposicion','fija','balance')[j]
                    family=('simple','potencia','mixta','simple')[j ^ site]
                    quality=('alta','minima_compresion','habitual','alta')[j ^ (0,2,3,1)[site]]
                    op=('gris','blanco','azul','negro')[j ^ (0,3,1,2)[site]] if glove else 'sin_guante'
                    rest,patchy,weak = rng.uniform(1.2,2),rng.random()<.3,rng.random()<.15
                    for t in range(1,9):
                        rows.append(('general',seeds[base],'completo',scene,op,light,family,quality,
                                     t,24,rest,False,patchy,weak))
    rng.shuffle(rows)
    return [('duracion', i, *r) for i,r in enumerate(rows)]

def others():
    tasks=[]
    for src in design():
        if src[10] in (3,4,5,6):
            for kind in ('simple','mixta','potencia'):
                if kind!=src[8]:
                    tasks.append((*src[2:8],kind,*src[9:]))
    assert len(tasks)==512
    random.Random(2026121502).shuffle(tasks)
    tasks=[('formas',i,*row) for i,row in enumerate(tasks)]
    return tasks


def generate(name,tasks):
    Path('build',name).mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(int(os.getenv('THREADS','8'))) as pool:
        rows=[]
        for row in pool.map(render,tasks):
            rows.append(row)
            if len(rows)%32==0:print(len(rows),flush=True)
    assert len(rows)==512 and len(set(r['id'] for r in rows))==512
    with Path('build',name+'.csv').open('w',newline='') as stream:
        out=csv.DictWriter(stream,fieldnames=rows[0])
        out.writeheader()
        out.writerows(rows)
if __name__=='__main__':
    generate('duracion',design())
    generate('formas',others())
