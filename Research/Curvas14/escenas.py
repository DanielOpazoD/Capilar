"""Bloques de diez duraciones de T90. Cada maniobra se crea con una semilla nueva."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import csv
import os
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Research.Identidad.generar import DECOYS, Escena, manos
from Research.Optica11.escenas import render as normal
from Research.Cobertura.evaluar import require

SEEDS = {'prueba': 2173017087, 'replica': 2235079183, 'cierre': 2333047911}
SITES = [('basal','oscuro','textura','retirada_gradual'),
         ('vecino','doble_campo','dedo_derecha','tres_dedos')]
GLOVES = ('azul','gris','negro','blanco')
LIGHTS = ('fija','fija','balance','exposicion')
QUALITIES = ('alta','minima_compresion','habitual','minima_compresion')
FAMILIES = ('simple','mixta','potencia')


def plan(name):
    rng = random.Random(SEEDS[name])
    tasks = []

    def add(group, scene, operator, light, family, quality, value, seconds):
        seed = SEEDS[name]+7919*len(tasks)
        kind = {'general':'completo','corte':'corte'}.get(group,'control')
        tasks.append((group,seed,kind,scene,operator,light,family,quality,value,seconds,
                      rng.uniform(1,2),rng.random()<.10,rng.random()<.3,rng.random()<.15))

    for i in range(10):
        for family in FAMILIES:
            for neighbors in range(2):
                for glove in range(2):
                    # Cada bloque incluye los cuatro sitios, las cuatro condiciones de luz
                    # y las cuatro calidades asignadas. Se permutan de forma independiente.
                    sites, lights = list(SITES[neighbors]), list(LIGHTS)
                    qualities, gloves = list(QUALITIES), list(GLOVES)
                    for values in (sites, lights, qualities, gloves):
                        rng.shuffle(values)
                    for j in range(4):
                        value = rng.uniform(max(.5,i),i+1)
                        add('general', sites[j], gloves[j] if glove else 'sin_guante',
                            lights[j],family,qualities[j],value,rng.uniform(16,26))
        for j in range(8):
            value = rng.uniform(max(.5,i),i+1)
            add('corte',rng.choice(SITES[j//4]),rng.choice(GLOVES) if j%2 else 'sin_guante',
                rng.choice(LIGHTS),rng.choice(FAMILIES),rng.choice(QUALITIES),
                value,min(value-.10,rng.uniform(.45,.95)*value))
    for i in range(120):
        for group in ('control','luz'):
            scene = DECOYS[(i//2)%len(DECOYS)] if group=='control' else ('flash_color','doble_flash')[(i//2)%2]
            add(group, scene, rng.choice(GLOVES) if i%2 else 'sin_guante',
                rng.choice(LIGHTS) if group=='control' else 'fija',
                'control', 'alta' if group=='luz' else rng.choice(QUALITIES),
                None, rng.uniform(6,18))
    require(len({row[1] for row in tasks})==len(tasks)==800,'Tamaño o semilla duplicada')
    rng.shuffle(tasks)
    return [(name,i,*row) for i,row in enumerate(tasks)]


class BroadTail(Escena):
    """En las series posteriores la potencia de la cola también cambia entre tomas."""
    def __init__(self, seed, light, weak, patchy):
        self.decay = random.Random(seed+31).uniform(1.05,3.3)
        super().__init__(seed,'potencia',light,weak,patchy)

    def recovery(self,x):
        return (1+(10**(1/self.decay)-1)*x**self.shape)**(-self.decay)


def render(task):
    (name,i,group,seed,kind,scene,operator,light,family,quality,t90,seconds,
     rest,hidden,patchy,weak) = task
    if name=='prueba' or family!='potencia':
        row=normal(task)
    else:
        effect=BroadTail(seed,light,weak if quality=='habitual' else False,patchy)
        if quality!='habitual':
            crf='6' if quality=='minima_compresion' else '12'
            effect.encoding=lambda hz,_:['-crf',crf,'-g',str(max(1,hz//2))]
        require(abs(effect.recovery(1)-.1)<1e-8,'Tiempo mal definido')
        row=manos.render((name,i,scene,seed,operator,hidden),duration=t90,tail=0,stress=effect,
                         recording=seconds,rest_time=None if hidden else rest)
        row.update(phase=effect.phase,registro=kind,calidad=quality,luz=light,
                   familia=family,estrato=group)
    require((row['expected']==1)==(kind!='control'),'Etiqueta')
    return dict(row,grabado=seconds)


def generate(name):
    tasks=plan(name)
    Path('build',name).mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(int(os.getenv('THREADS',6))) as pool:
        rows=[]
        for row in pool.map(render,tasks):
            rows.append(row)
            if len(rows)%100==0:
                print(name,len(rows),flush=True)
    with Path('build',name+'.csv').open('w',newline='') as stream:
        out=csv.DictWriter(stream,fieldnames=rows[0])
        out.writeheader()
        out.writerows(rows)


if __name__=='__main__':
    generate(sys.argv[1])
