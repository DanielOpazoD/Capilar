"""Contrastes de tiempos y repeticiones por ruido sin cambiar la anatomía."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
import banco30
import escenas27

# nombre de generador de 30, semilla, familias, clips primarios, familias repetidas
EXAM={'mezcla31':('mezcla30',31107,96,10,32),'final31':('final30',31117,96,8,32),
      'camara31':('camara30',31127,72,10,24),'habitual31':('habitual30',31137,96,7,32),
      'negativos31':('negativos30',31147,60,6,20)}
DEV={'pares31':('forma30',31157,180),'seleccion31':('elige30',31167,66)}
NAMES=(*DEV,*EXAM)


def total(s):
    if s in DEV:
        return DEV[s][2]*6
    _,_,n,m,r=EXAM[s]
    return (n+r)*m


def replica(row,s,seed,i):
    key=sha256(f'estabilidad31/{s}/{i}/{seed}'.encode()).hexdigest()[:22]
    return dict(row,original=row['key'],key=key,noiseSeed=seed*100000+50000+i)


def design(s):
    if s in DEV:
        name,seed,n=DEV[s]
        ids=set(np.random.default_rng(seed).choice(banco30.SETS[name][1],n,replace=False))
        for i,r in enumerate(banco30.design(name)):
            if r['group'] in ids and not r['control']:
                yield replica(r,s,seed,i)
        return
    name,seed,n,m,extra=EXAM[s]
    ids=set(np.random.default_rng(seed+21).choice(n,extra,replace=False))
    original=banco30.SETS[name]
    try:
        banco30.SETS[name]=(seed,n,m)
        for i,r in enumerate(banco30.design(name)):
            yield r
            if r['group'] in ids:
                yield replica(r,s,seed,i)
    finally:
        banco30.SETS[name]=original
        banco30.register()


def render(job):
    folder,rows,habitual=job
    fn=escenas27.render if habitual else banco30.render
    return fn((folder,rows))


def generate(d,s):
    folder=d/s/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs=defaultdict(list)
    for row in design(s):
        local=row['variant']=='ceroLocal'
        jobs[row['group'],local,'original' in row].append(row)
    if sum(map(len,jobs.values()))!=total(s):
        raise ValueError('Tamaño no previsto')
    with ProcessPoolExecutor(9) as pool,(folder.parent/'truth.jsonl').open('x') as out:
        for group in pool.map(render,((folder,g,s=='habitual31') for g in jobs.values())):
            for r in group:
                print(json.dumps(r,allow_nan=False),file=out,flush=True)
    print('Generado',s,total(s),flush=True)


if __name__=='__main__':
    d=Path(sys.argv[1])
    task,s=sys.argv[2:4]
    if s not in NAMES:
        raise ValueError('Banco desconocido')
    if task=='generar':
        generate(d,s)
    elif task=='observar':
        from observar30 import collect
        from senal30 import extract
        banco30.SETS[s]=(0,1,total(s))
        collect(d,s,True)
        extract(d,s)
    else:
        raise ValueError('Acción desconocida')
