"""Tomas independientes. Ejecutar en un directorio temporal de ingeniería."""
from concurrent.futures import ProcessPoolExecutor
import csv
import os
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from Research.Observador.banco import Escena, Experiment, manos, SITES, LOOKS

CONTROLS = ('flash_color', 'doble_flash', 'flash_color', 'doble_flash',
            'luz_puntual', 'dos_manchas', 'otro_dedo', 'vecino_cambia',
            'una_dorsal', 'dos_dedos', 'enfrentados', 'desincronizado',
            'doble_asimetrico', 'sin_palidez', 'pulso', 'brillo', 'balance', 'sombra')
RANGES = [(0.55, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 7), (7, 9), (9, 10.5)]


def design(name):
    n, seed = {'ensayo': (1, 51672741), 'prueba': (4, 81925150)}[name]
    rng = random.Random(seed)
    def mixed(values, count):
        items = list(values) * (count//len(values)+1)
        items = items[:count]
        rng.shuffle(items)
        return items
    items = []
    for tag, count in [('completo',120*n), ('corte',20*n), ('control',180*n)]:
        for i, (site, look, light, family, quality, interval) in enumerate(zip(
            mixed(CONTROLS if tag == 'control' else SITES, count), mixed(LOOKS, count),
            mixed(['fija']*6+['balance','exposicion'], count),
            mixed(['simple','simple','potencia','mixta'], count),
            mixed(['alta','alta','alta','habitual'], count), mixed(RANGES,count))):
            T = None if tag == 'control' else rng.uniform(*interval)
            post = rng.uniform(19,23) if tag != 'corte' else rng.uniform(.58,.98)*T
            if tag=='control' and i%2: post = rng.uniform(3,12)
            hidden = rng.random()<.10
            items.append((seed+997*len(items),tag,site,look,light,family,quality,T,
                          post,rng.uniform(1.2,2.05),hidden,rng.random()<.30,rng.random()<.15))
    rng.shuffle(items)
    return [(name, i, *v) for i, v in enumerate(items)]


def render(task):
    name,i,seed,tag,site,look,light,family,quality,T,post,rest,hidden,patchy,weak = task
    if quality=='alta':
        effect = Escena(seed,family,light,False,patchy)
        if family != 'mixta':
            effect.shape = max(1.2, effect.shape)
        effect.encoding = lambda hz, _: ['-crf','12','-g',str(max(1,hz//2))]
    else:
        effect = Experiment(seed,family,light,weak,patchy)
    assert abs(effect.recovery(1)-.1)<1e-7
    row = manos.render((name,i,site,seed,look,hidden), duration=T,tail=0,stress=effect,
                       recording=post,rest_time=None if hidden else rest)
    return dict(row, phase=effect.phase, registro=tag, calidad=quality, luz=light, familia=family)


if __name__ == '__main__':
    group = sys.argv[1]
    tasks = design(group)
    path = Path('build')
    (path/group).mkdir(exist_ok=False,parents=True)
    with ProcessPoolExecutor(int(os.getenv('THREADS',5))) as pool:
        rows = list(pool.map(render,tasks))
    assert len({r['seed'] for r in rows}) == len(tasks)
    with (path/(group+'.csv')).open('w',newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(group,len(rows),'vídeos')
