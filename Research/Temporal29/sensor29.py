"""Intervención sobre ruido y luz con el comienzo idéntico píxel a píxel dentro de cada trío."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys

import numpy as np
import banco24
import banco26
import banco29
import observar26
import sensores26
from variable29 import measure

NAME='sensor29'
CONFIG=(29501,48,24)
LIGHT=('fija','global','local')
DURATIONS=(6.,7.5,9.)
SURFACE=banco26.layers


def register():
    banco29.SETS[NAME]=CONFIG
    banco29.register()


def design():
    register()
    seed=CONFIG[0]
    for r in banco29.design(NAME):
        if r['variant']!='base2':
            continue
        i=r['group']
        for j,kind in enumerate(LIGHT):
            for noisy in (False,True):
                for k,t in enumerate((*DURATIONS,7.5)):
                    tag=kind+str(int(noisy))+str(k)
                    key=sha256(f'sensor29/{seed}/{i}/{tag}'.encode()).hexdigest()[:20]
                    # La misma secuencia de ruido en las tres recuperaciones.
                    # Los controles no la comparten. No usar para entrenar.
                    noise=seed*100000+20*i+4*j+2*int(noisy)+int(k==3)
                    yield dict(r,variant=tag,key=key,control=k==3,slot=k,
                               source=dict(r['source'],wash=0.),cfg=dict(r['cfg'],t90=t),
                               camera='fija',shifted=False,moving=False,stress=False,
                               law='amplia',lit=kind!='fija',gloss=None if kind=='fija' else 6.5,
                               lightA=6.5,lightShape=1.,exposure=kind,curve='inicio',equal=True,
                               noisy=noisy,noiseSeed=noise)


class Fixed(banco24.Sensor):
    def frame(self,radiance):
        if self.noisy:
            return super().frame(radiance)
        return np.rint(255*banco24.encode(radiance,0)).astype('uint8')


def surface(scene,row,t):
    layers,xy=SURFACE(scene,row,t)
    # Igual amplitud central, dos distribuciones espaciales. El pulpejo
    # simulado está inmóvil y la luz adicional decae con su propio reloj.
    y,x=np.indices(layers.shape[1:3])
    cx,cy=xy*(scene.w/90)
    profile=1.
    if row['exposure']=='local':
        profile=np.exp(-.5*((x-cx)**2+(y-cy)**2)/9.**2)[:,:,None]
    layers[4]=profile*np.array([.044,.053,.051],'f')
    return layers,xy


def render(job):
    old=sensores26.Sensor,banco26.layers
    rows=iter(job[1])
    def factory(*args):
        cam=Fixed(*args)
        cam.noisy=next(rows)['noisy']
        # CRF 0 evita que la codificación con pérdida anticipe diferencias
        # de fotogramas futuros. Se conserva la conversión a YUV 4:2:0.
        cam.crf=0
        return cam
    try:
        sensores26.Sensor,banco26.layers=factory,surface
        return banco29.render(job)
    finally:
        sensores26.Sensor,banco26.layers=old


def generate(g):
    folder=g/NAME/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design():
        jobs.setdefault((r['group'],r['exposure']),[]).append(r)
    with ProcessPoolExecutor(8) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for pack in pool.map(render,((folder,group) for group in jobs.values())):
            for row in pack:
                print(json.dumps(row),file=f,flush=True)
    print('Generado',NAME,flush=True)


if __name__=='__main__':
    register()
    g,h=map(Path,sys.argv[1:3])
    mode=sys.argv[3]
    if mode=='video':
        generate(g)
    elif mode in ('cache','seguir'):
        observar26.collect(g,h.parent/'r24',NAME,CONFIG[1]*CONFIG[2],mode=='seguir')
    elif mode=='leer':
        measure(g,h,NAME)
    else:
        raise ValueError(mode)
