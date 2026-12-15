"""Controles pareados tras cerrar la comparación de versiones."""
from dataclasses import replace
import json
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Factores15.escenas import Take, FAMILIES, GLOVES, SITES, generate, plan, require


def lights():
    rng=random.Random(3107000019)
    cases=[]
    for i in range(64):
        base=Take(3107000019+8009*i,rng.choice(SITES[i%2]),
                  rng.choice(GLOVES) if (i//2)%2 else 'sin_guante',
                  FAMILIES[(i//4)%4],rng.uniform(.5,10),rng.uniform(16,24),
                  rng.uniform(1,2),rng.uniform(.015,.25),crf=rng.choice((6,8,12,20)))
        empty=replace(base,no_response=True,duration=0,kind='control',family='control')
        for tag,a in [('respuesta',base),('solo_retirada',empty),
                      ('sin_operador',replace(empty,no_operator=True))]:
            for spot in ('ninguno','fijo','movil'):
                cases.append(replace(a,spot=spot,variant=tag+'_'+spot))
    rng.shuffle(cases)
    return [('luces',i,a) for i,a in enumerate(cases)]


def replays(root):
    cases=[]
    for group in ('largas','largas2'):
        responses=json.loads((root/'test'/(group+'.json')).read_text())
        for _,i,a in plan(group):
            if responses.get(f'{i:04d}',{}).get('status')=='propuesta':
                for repeat in (0,.12,.4):
                    cases.append(replace(a,repeat=repeat,variant=f'{group}_{i:04d}_{repeat}'))
    require(cases,'Sin propuestas para repetir')
    return [('repeticion',i,a) for i,a in enumerate(cases)]


if __name__=='__main__':
    for tasks in [replays(Path.cwd()),lights()]:
        generate(tasks[0][0],tasks)
