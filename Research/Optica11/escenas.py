"""Vídeos independientes de desarrollo. La luz adversa se suma antes de comprimir."""
import csv
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import random
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from Research.Identidad.generar import SITES, DECOYS, LOOKS, render as general, Escena, manos


class Lighting(Escena):
    def prepare(self, lag, gain, x, y, positive):
        lag, gain = super().prepare(lag, gain, x, y, positive)
        if positive:
            gain *= 1 + self.imbalance * np.tanh(self.scale*x)[:, :, None]
        else:
            # Luz localizada, aditiva y coloreada. Se solapa deliberadamente
            # con el rango RGB de las recuperaciones simuladas.
            gain[:, :, 0] = self.red * gain[:, :, 1]
            gain[:, :, 2] = self.blue * gain[:, :, 1]
        return lag, gain


def design(name):
    base = {'prueba':221761217, 'replica':327910393, 'contraste':566770613}[name]
    rng = random.Random(base)
    tasks = []

    def deal(options, n):
        values = list(options)*(n//len(options))
        assert len(values)==n
        rng.shuffle(values)
        return values

    for stratum,n in [('general',480), ('lateral',240), ('corte',80),
                      ('control',400), ('luz',400)]:
        sites = {'lateral':('vecino','doble_campo','tres_dedos','dedo_derecha'),
                 'control':DECOYS, 'luz':('flash_color','doble_flash')}.get(stratum,SITES)
        kind = 'control' if stratum in ('control','luz') else ('corte' if stratum=='corte' else 'completo')
        for j,(scene,operator,light,family,quality) in enumerate(zip(
                deal(sites,n),deal(LOOKS,n),deal(['fija']*6+['balance','exposicion'],n),
                deal(['simple','simple','mixta','potencia'],n),
                deal(['minima_compresion','alta','alta','habitual'],n))):
            t90 = rng.uniform(5.1,9) if j%2 else rng.uniform(.65,4.95)
            seconds = rng.uniform(18,24)
            if kind=='corte': seconds=t90*rng.uniform(.45,.95)
            if kind=='control':
                t90=None
                seconds=rng.uniform(5,16)
            if stratum=='lateral':
                t90=rng.uniform(5.1,8.6)
                seconds=3.6*t90
                quality='minima_compresion'
                light='fija'
                family='simple'
            if stratum=='luz':
                quality='alta'
                light='fija'
                family='control'
            seed=base+8191*len(tasks)
            tasks.append((stratum,seed,kind,scene,operator,light,family,quality,t90,seconds,
                          rng.uniform(1.2,2),rng.random()<.12,rng.random()<.3,rng.random()<.15))
    rng.shuffle(tasks)
    return [(name,i,*args) for i,args in enumerate(tasks)]


def render(task):
    (name,i,stratum,seed,kind,scene,operator,light,family,quality,t90,seconds,
     rest,hidden,patchy,weak) = task
    if stratum not in ('lateral','luz'):
        row=general((name,i,*task[3:]))
    else:
        rng=random.Random(seed+129)
        effect=Lighting(seed,family,light,False,False)
        effect.red=rng.uniform(.21,.64)
        effect.blue=rng.uniform(.80,1.08)
        effect.imbalance=rng.uniform(.32,.48)*rng.choice((-1,1))
        effect.scale=rng.uniform(3,7)
        effect.shape=rng.uniform(1.25,1.7)
        effect.lag=rng.uniform(.04,.18) if stratum=='lateral' else rng.uniform(.08,.31)
        crf='6' if stratum=='lateral' else '12'
        effect.encoding=lambda hz,_:['-crf',crf,'-g',str(max(1,hz//2))]
        row=manos.render((name,i,scene,seed,operator,False),duration=t90,tail=0,
                         stress=effect,recording=seconds,rest_time=rest)
        row.update(phase=effect.phase,registro=kind,calidad=quality,luz=light,familia=family)
    return dict(row,estrato=stratum)


if __name__=='__main__':
    group=sys.argv[1]
    Path('build',group).mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(int(os.getenv('THREADS',5))) as pool:
        rows=[]
        for row in pool.map(render,design(group)):
            rows.append(row)
            if len(rows)%100==0:print(group,len(rows),flush=True)
    with Path('build',group+'.csv').open('w',newline='') as stream:
        out=csv.DictWriter(stream,fieldnames=rows[0])
        out.writeheader()
        out.writerows(rows)
