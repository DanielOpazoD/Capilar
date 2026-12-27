"""Misma maniobra a 30 Hz. Solo se recorta la grabación, sin regenerar el movimiento."""
import csv
import hashlib
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import random
import subprocess
import sys

from series import require,generate,SEEDS,design
from Research.Factores15.escenas import Take,FAMILIES

NAMES=('breve','prolongada','reposo')
def closeups():
    rng=random.Random(4251000003)
    tasks=[]
    for i in range(120):
        kind='control' if i>=96 else 'completo'
        site='basal' if i<96 else ('sin_palidez','flash_color','otro_dedo','doble_flash')[i%4]
        duration=rng.uniform(.78,1.55) if i<64 else rng.uniform(2.2,5.9) if i<96 else 0
        a=Take(4251000003+8009*i,site,'sin_guante',FAMILIES[i%4] if duration else 'control',
               duration,15,1.5,rng.uniform(.055,.12),kind,rate=30,
               motion=rng.choice((0,.22)),crf=rng.choice((6,8,12)),gain=rng.choice((.9,1,1.2)),
               light='exposicion' if i%5==0 else 'fija',spot='fijo' if i>=108 else 'ninguno')
        tasks.append(a)
    rng.shuffle(tasks)
    seeds={a.seed for a in tasks}
    require(len(seeds)==len(tasks) and all(seeds.isdisjoint(a.seed for _,_,a in design(k))
                                           for k in SEEDS),'Solapamiento')
    return [('original',i,a) for i,a in enumerate(tasks)]


def decoded(path):
    # Se comprueba YUV, incluidos los límites de cada recorte.
    import av
    with av.open(str(path)) as f:
        return [hashlib.sha256(frame.to_ndarray(format='yuv420p')).digest() for frame in f.decode(video=0)]


def crop(a):
    src=Path('build/original')/(a['id']+'.mp4')
    full=decoded(src)
    rows={}
    for name in NAMES:
        first=0 if name=='reposo' else 45
        post=1.8 if name=='breve' else 15
        end=math.ceil(30*(a['release']+post))
        target=Path('build')/name/src.name
        subprocess.run(['ffmpeg','-loglevel','error','-threads','1','-i',str(src),'-vf',
                    f'trim=start_frame={first}:end_frame={end},setpts=PTS-STARTPTS','-an',
                    '-c:v','libx264','-threads','1','-preset','ultrafast','-qp','0',str(target)],check=True)
        hashes=decoded(target)
        require(len(hashes)==end-first and hashes==full[first:end],'Recorte distinto')
        kind='corte' if a['registro']=='completo' and a['t90']>post else a['registro']
        rows[name]=dict(a,release=a['release']-first/30,registro=kind,grabado=post,
                        rest=a['rest']-first/30,variante=name,sha_rgb='',sha_yuv=hashlib.sha256(b''.join(hashes)).hexdigest())
    return rows


if __name__=='__main__':
    original=generate('original',closeups())
    for name in NAMES:Path('build',name).mkdir()
    with ThreadPoolExecutor(int(os.getenv('THREADS','4'))) as pool:
        rows=list(pool.map(crop,original))
    for name in NAMES:
        with Path('build',name+'.csv').open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0][name])
            w.writeheader()
            w.writerows(r[name] for r in rows)
