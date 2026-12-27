"""Solapamiento entre luz y recuperación, medido después de predecir."""
import numpy as np
from evidencia63 import core
from evaluar61 import joint
from pixeles61 import CLOCK

def overlap(v):
    raw=core(v['z']['flow'][...,3])
    visible=core(v['z']['flow'][...,2])>.5
    keys={int(i):j for j,i in enumerate(v['z']['index'])}
    for i,(r,e) in enumerate(v['records']):
        detail=v['audit'][i]
        detail['coincidencia']='sin cruce' if not r['T'] else 'sin ancla'
        if not r['T'] or i not in keys:continue
        j=keys[i]
        when=abs(CLOCK+r['onset']-r['start']-r['T'])<=.45
        if not when.any() or not (visible[j,when].sum(1)>=5).any():
            detail['coincidencia']='sin soporte'
            continue
        hot=((raw[j,when]>=.1)&visible[j,when]).sum(1)
        detail['coincidencia']='simultáneo' if (hot>=3).any() else 'sin solapamiento intenso'
        detail['puntosConBrillo']=int(hot.max())

def breakdown(views):
    strata={}
    for v in views:
        for d,p in zip(v['audit'],v['records']):
            strata.setdefault(d['coincidencia'],[]).append(p)
    return {k:joint(*zip(*v)) for k,v in strata.items()}

def targeted(p,get,reduce,csv_file,out):
    import coincidente63
    v=get('coincide',p)
    overlap(v)
    csv_file(out/'Coincidencia.csv',v['audit'])
    by={view:reduce([pair for pair in v['records'] if pair[0]['view']==view])
            for view in ('sin barrido','en el cruce','sin cruce')}
    by['overlap']=breakdown([v])
    by['total']=reduce(v['records'])
    return by
