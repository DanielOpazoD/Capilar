"""Reflejos de desarrollo. Las semillas no son de calibración ni de evaluación."""
from dataclasses import replace
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Color16.series import spots,verify
from Research.Factores15.escenas import generate,require


def extra():
    tasks=[]
    rng=random.Random(169932)
    for first in (4007000017,4107000017):
        for i,a in enumerate(spots(first,False)):
            t=(i//4)%10
            v=replace(a,duration=rng.uniform(max(.5,t),t+1),
                      family=('simple','mixta','potencia','lognormal')[(i//40+t)%4])
            tasks.append(v)
            if (i//4+i%4)%4==0:tasks.append(replace(v,spot='ninguno',variant='base'))
    rng.shuffle(tasks)
    require(verify().isdisjoint(a.seed for a in tasks) and len(tasks)==600,'Refuerzo no independiente')
    return [('refuerzo',i,a) for i,a in enumerate(tasks)]


if __name__=='__main__':
    generate('refuerzo',extra())
