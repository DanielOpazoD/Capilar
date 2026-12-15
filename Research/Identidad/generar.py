"""Escenas nuevas de contacto, vecinos y retirada. Ninguna selección según la salida."""
import csv
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from Research.Cobertura.generar import RANGES, LOOKS, Escena, Experiment, manos

SITES = ('tres_dedos','dedo_derecha','doble_campo','vecino','tres_dedos','dedo_derecha',
         'basal','oscuro','textura','retirada_gradual')
DECOYS = ('dos_dedos','vecino_cambia','otro_dedo','doble_flash','doble_asimetrico',
          'dos_dedos','vecino_cambia','otro_dedo','doble_flash','dos_dedos',
          'flash_color','luz_puntual','dos_manchas','una_dorsal','enfrentados',
          'desincronizado','sin_palidez','pulso','brillo','balance')


def design(name):
    seed, n = {'desarrollo':(491070211,1), 'prueba':(379016021,4),
               'replica':(805231663,4),'confirmacion':(1780291703,2)}[name]
    rng = random.Random(seed)
    def distribute(choices, count):
        values = list(choices)*(count//len(choices)+1)
        values = values[:count]
        rng.shuffle(values)
        return values
    tasks = []
    sizes=[('completo', (300 if name=='replica' else 150)*n), ('control',180*n), ('corte',20*n)]
    if name=='confirmacion':
        sizes=[('completo',300),('control',320),('corte',80)]
    for kind, count in sizes:
        cases = zip(distribute(DECOYS if kind=='control' else SITES,count),
                    distribute(LOOKS,count), distribute(['fija']*6+['balance','exposicion'],count),
                    distribute(['simple','simple','potencia','mixta'],count),
                    distribute(['alta','alta','habitual','minima_compresion'],count),
                    distribute(RANGES,count))
        for i, (site,look,light,family,quality,interval) in enumerate(cases):
            t = None if kind=='control' else rng.uniform(*interval)
            post = rng.uniform(18,22)
            if kind=='corte': post = t*rng.uniform(.48,.96)
            if kind=='control': post = rng.uniform(4,16)
            tasks.append((seed+len(tasks)*8191,kind,site,look,light,family,quality,
                          t,post,rng.uniform(1.15,2.05),rng.random()<.12,
                          rng.random()<.3,rng.random()<.15))
    rng.shuffle(tasks)
    return [(name,i,*args) for i,args in enumerate(tasks)]


def render(task):
    name,i,seed,kind,site,look,light,family,quality,t,post,rest,hidden,patchy,weak = task
    if quality=='habitual':
        effect=Experiment(seed,family,light,weak,patchy)
    else:
        effect=Escena(seed,family,light,False,patchy)
        if family!='mixta': effect.shape=max(1.2,effect.shape)
        crf = '6' if quality=='minima_compresion' else '12'
        effect.encoding=lambda hz,_: ['-crf',crf,'-g',str(max(1,hz//2))]
    assert abs(effect.recovery(1)-.1)<1e-7
    row=manos.render((name,i,site,seed,look,hidden),duration=t,tail=0,stress=effect,
                     recording=post,rest_time=None if hidden else rest)
    return dict(row,phase=effect.phase,registro=kind,calidad=quality,luz=light,familia=family)


if __name__=='__main__':
    name=sys.argv[1]
    tasks=design(name)
    (Path('build')/name).mkdir(exist_ok=False,parents=True)
    with ProcessPoolExecutor(int(os.getenv('THREADS',5))) as pool:
        rows=[]
        for row in pool.map(render,tasks):
            rows.append(row)
            if len(rows)%100==0:print(name,len(rows),flush=True)
    with (Path('build')/(name+'.csv')).open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(name,len(rows),'vídeos',flush=True)
