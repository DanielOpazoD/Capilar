"""Escenas independientes para calibración y evaluación. No se consulta al modelo."""
from dataclasses import replace
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import generate,plan,require,Take,GLOVES,SITES,FAMILIES

PANELS=('calibracion','prueba','replica','largas','reflejos')


def spots(first,paired):
    rng=random.Random(first)
    for i in range(240):
        t=(i//16)%10
        a=Take(first+8009*i,rng.choice(SITES[i%2]),
               rng.choice(GLOVES) if (i//2)%2 else 'sin_guante',FAMILIES[(i//4)%4],
               rng.uniform(max(.5,t),t+1),rng.uniform(17,25),
               rng.uniform(1,2),rng.uniform(.02,.24),crf=rng.choice((6,8,12,20)),
               gain=rng.choice((.85,1,1.2)))
        if paired: yield a
        yield replace(a,spot='fijo',variant='reflejo')


def design(name):
    if name=='calibracion':
        tasks=[a for batch,seed in [('prueba',3207000017),('largas',3307000017)]
               for _,_,a in plan(batch,seed) if a.kind=='completo']
        tasks.extend(spots(3407000017,False))
    elif name=='reflejos':
        tasks=list(spots(3807000017,True))
    else:
        start={'prueba':3507000017,'replica':3607000017,'largas':3707000017}[name]
        tasks=[a for _,_,a in plan(name,start)]
    random.Random(160670+PANELS.index(name)).shuffle(tasks)
    return [(name,i,a) for i,a in enumerate(tasks)]


def verify():
    seen=set()
    for name,n in zip(PANELS,(960,800,800,400,480)):
        batch=design(name)
        seeds={a.seed for g,i,a in batch}
        require(len(batch)==n and len(seeds)==(240 if name=='reflejos' else n)
                and seen.isdisjoint(seeds),'Solapamiento o tamaño en '+name)
        seen.update(seeds)
    return seen


if __name__=='__main__':
    verify()
    for name in sys.argv[1:]:
        generate(name,design(name))
