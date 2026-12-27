"""¿Cambia la lectura si sólo se separa la parte tardía de dos recuperaciones?"""
from pathlib import Path
import sys
import banco29
import observar26
from variable29 import generate,measure

NAME='inicio29'
CONFIG=(29413,144,6)


def register():
    banco29.SETS[NAME]=CONFIG
    banco29.register()


def design():
    register()
    for r in banco29.design(NAME):
        if r['slot']<2:
            continue
        equal=r['lit']
        lit=bool(r['group']%2) if not r['control'] else r['lit']
        yield dict(r,variant=('comun' if equal else 'libre')+str(r['slot']),curve='inicio',
                   equal=equal,lit=lit,gloss=r['lightA'] if lit else None)


if __name__=='__main__':
    register()
    g,h=map(Path,sys.argv[1:3])
    mode=sys.argv[3]
    if mode=='video':
        generate(g,NAME,design())
    elif mode in ('cache','seguir'):
        observar26.collect(g,h.parent/'r24',NAME,CONFIG[1]*CONFIG[2],mode=='seguir')
    elif mode=='leer':
        measure(g,h,NAME)
    else:
        raise ValueError(mode)
