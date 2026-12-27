"""Muestra inédita del generador de la ronda 31. Reproducir sus trayectorias y admisión."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import numpy as np

import banco31
from extraer33 import decode,sampled,paired,usable,BUILD
from observar30 import observe_samples,pose
from rejilla34 import ROOT,build
from series33 import one

BANK='transferencia'


def design():
    for i,(name,params) in enumerate(list(banco31.EXAM.items())):
        mode,_,_,size,_=params
        banco31.EXAM[name]=(mode,34501+i,24,size,0)
        try:
            for r in banco31.design(name):
                r.update(variant31=name)
                yield r
        finally:
            banco31.EXAM[name]=params


def render(job):
    folder,rows=job
    return banco31.render((folder,rows,rows[0]['variant31']=='habitual31'))


def trace(path):
    file=ROOT/'trazas'/BANK/(path.stem+'.npz')
    if file.exists():
        return
    t,img,f=decode(path)
    o=observe_samples(sampled(t,img),pose(BUILD/'r24'))
    a=dict(digest=sha256(path.read_bytes()).hexdigest())
    if usable(o):
        a.update(reason='',**paired(t,f,o))
    else:
        a.update(reason='seguimiento')
    np.savez(file,**a)


def run():
    folder=ROOT/BANK/'clips'
    folder.mkdir(parents=True,exist_ok=True)
    truth=folder.parent/'truth.jsonl'
    tmp=truth.with_suffix('.part')
    traces=ROOT/'trazas'/BANK
    traces.mkdir(parents=True,exist_ok=True)
    groups=defaultdict(list)
    for r in design():
        groups[r['variant31'],r['group'],r['variant']=='ceroLocal'].append(r)
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        if not truth.exists():
            with tmp.open('w') as f:
                for j,rows in enumerate(pool.map(render,[(folder,g) for g in groups.values()])):
                    for r in rows:
                        r['group']=r['variant31']+'-'+str(r['group'])
                        print(json.dumps(r,allow_nan=False),file=f,flush=True)
                    if j%12==11:
                        print('grupos',j+1,'de',len(groups),flush=True)
            tmp.replace(truth)
        files=sorted(folder.glob('*.mp4'))
        assert len(files)==984
        list(pool.map(trace,files,chunksize=6))
        rows=list(pool.map(one,sorted(traces.glob('*.npz')),chunksize=8))
    keys,hashes,reasons,data=zip(*rows,strict=True)
    old,raw,info=map(np.stack,zip(*(d for d in data if d is not None),strict=True))
    np.savez(ROOT/'series'/(BANK+'.npz'),keys=keys,hashes=hashes,reasons=reasons,x=old,raw=raw,info=info)
    build(BANK)


if __name__=='__main__':
    run()
