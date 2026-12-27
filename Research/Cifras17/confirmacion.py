"""Lotes nuevos de confirmación y prueba de la guía de grabación."""
from dataclasses import replace
import sys
from series import design,generate,require,plan,SEEDS
from tomas import closeups
from datos import training

NEW={'campo_a':3951000003,'campo_b':3961000003,'guia':3971000003,'lenta':3981000003}


def new_design(name):
    batch=plan('largas' if name=='lenta' else 'prueba',NEW[name])
    result=[]
    for _,i,a in batch:
        if name=='guia':
            # Se mantienen las zonas, las duraciones y los reflejos del lote.
            # Asegurar 1,5 s de reposo, cámara quieta, luz fija y 30 fps.
            a=replace(a,rate=30,light='fija',rest=1.5,crf=8,motion=0,noise=0)
        result.append((name,i,a))
    return result


def separate():
    train,dev=training()
    used={int(r['lab']['seed']) for r in train+dev}
    used.update(a.seed for k in SEEDS for _,_,a in design(k))
    used.update(a.seed for _,_,a in closeups())
    for name in NEW:
        batch=new_design(name)
        seeds={a.seed for _,_,a in batch}
        require(len(seeds)==len(batch) and used.isdisjoint(seeds),'Escenas duplicadas')
        used.update(seeds)


if __name__=='__main__':
    separate()
    for k in sys.argv[1:]:generate(k,new_design(k))
