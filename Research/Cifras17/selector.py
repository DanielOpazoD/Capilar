"""Selecciona si se puede mostrar un cruce previo. No predice un T90 nuevo."""
import json
import math
from pathlib import Path

import numpy as np

from datos import HERE,require

COLOR=json.loads((HERE.parents[1]/'Resources/ColorEnvelope.json').read_text())
# Orden de ColorRisk.names. Se omiten el estado, los indicadores de rutas auxiliares
# y las alternativas que faltan sistemáticamente en los casos de discrepancia.
BASE=[0,1,2,3,4,7,8,9,10,11,12,13,14,15,16,17,18,19,*range(31,43)]


def tree_sum(m,x):
    value=m['offset']
    for t in m['trees']:
        i=0
        while t[i][0]>=0:
            col,v,l,h,_=t[i]
            i=l if x[col]<=v else h
        value+=t[i][4]
    return value


def light(x):
    return tree_sum(COLOR['optics'],np.asarray(x,dtype=np.float32).tolist())


def vector(raw):
    x=raw.get('colorFeatures')
    c=raw.get('seconds')
    if not x or len(x)!=43 or not all(map(math.isfinite,x)) or not c or not .5<=c<=10:return
    if not (x[20] in (0,1,2) and x[21:24]==[1,1,0] and 1/37<=c*x[1]<=1/19
            and 0<=x[0]<1 and x[7]>-1 and x[8]>0 and x[9]>=0
            and abs(x[12])<=.08 and 0<=x[16]<=.06):return
    score=light(x)
    if score>COLOR['threshold']:return
    m=max(.15,.05*c)
    delta=-c*x[7]/m
    hidden=1-10**(-(x[0]/(1+x[7]))**x[8])
    return [x[i] for i in BASE]+[c,abs(delta),delta,score,hidden,c*x[0],
            x[42]*x[31],x[31]*x[1],-x[7]*x[42],x[1]*c/m,x[9]/max(x[42],.01),
            x[14]*c/m,x[13]*c/m]


def route(r):
    if r.get('point') is not False or r.get('state')!='estable' or r.get('rescued') is not False:return
    if r.get('limits') not in (['cruce_y_ajuste'],['color_repetido']):return
    if not r.get('locked') or r.get('follow')!='sin_patron' or r.get('spatial')!='sin_patron':return
    x=vector(r)
    if x is None:return
    c=r['seconds']
    m=max(.15,.05*c)
    if (r.get('learnedLight',False) or r['following']<max(2*c,r['needed']) or r['optical']>.045
        or abs(r['rest'])>.055 or x[0]>.18 or r['reps']<48 or r['fitReps']<48
        or max(r['longest'],r['gap'],r['shift'])>m or x[29]<=.05 or x[34]>.12
        or not 0<r['fit'] or not 0<r['power']):return
    reason=r['limits'][0]
    if reason=='color_repetido':
        if (r.get('localConflict') is not False or abs(r.get('localGreen',-1)-c)>m
            or min(r.get('freshRight',0),r.get('freshLeft',0))<=0 or r.get('localHold',math.inf)>m):return
    return reason,x


def evaluate(model,r):
    candidate=route(r)
    if not candidate:return
    reason,x=candidate
    x=np.asarray(x,dtype=np.float32).tolist()
    vote=1/(1+math.exp(-tree_sum(model['accuracy'],x)))
    residual=max(0,min(2,tree_sum(model['error'],x)))
    forests=tree_sum(model['forests'],x)
    score=(vote+1-residual/2+forests)/4
    return reason,score
