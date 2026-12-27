"""Desafío específico independiente. No participa en el entrenamiento ni en el mínimo de altas."""
from pathlib import Path
import random
from series import generate,require
from Research.Factores15.escenas import Take,FAMILIES,GLOVES


def challenge():
    rng=random.Random(3991000003)
    tasks=[]
    for i in range(240):
        control=i>=120
        site='flash_color' if control else 'basal'
        duration=0 if control else rng.uniform(.65,6)
        tasks.append(Take(3991000003+8009*i,site,'sin_guante' if i%2 else rng.choice(GLOVES),
             'control' if control else FAMILIES[(i//2)%4],duration,16,
             rng.uniform(1,2),rng.uniform(.025,.17),'control' if control else 'completo',
             crf=rng.choice((6,8,12)),gain=rng.choice((.9,1,1.2)),light='exposicion',
             spot='ninguno' if control or i%3 else 'fijo'))
    rng.shuffle(tasks)
    return [('destellos',i,a) for i,a in enumerate(tasks)]


if __name__=='__main__':generate('destellos',challenge())
