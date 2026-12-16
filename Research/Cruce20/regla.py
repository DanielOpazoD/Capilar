"""Especificación de referencia para la revisión experimental, sin acceso a etiquetas."""
import json
import math
from pathlib import Path
import numpy as np
from datos import vector

ROOT=Path(__file__).resolve().parents[2]
FILE=ROOT/'Resources/CrossingRisk.json'
FOREST=json.loads(FILE.read_text())['model']

def score(x,c):
    v=np.asarray(vector(dict(colorFeatures=x,seconds=c)),dtype=np.float32).tolist()
    total=FOREST['offset']
    for tree in FOREST['trees']:
        i=0
        while tree[i][0]!=-1:
            j,cut,left,right,_=tree[i]
            i=left if v[j]<=cut else right
        total+=tree[i][4]
    return 1/(1+math.exp(-total))

def evidence(times, zones, rgb, c):
    t=np.array(times)
    fresh=np.max(np.abs(np.diff(np.asarray(rgb),axis=1)),axis=2)>1e-5
    window=np.abs(t[1:]-c)<=.35
    if not window.any():return 'sin_ventana'
    unstuck=t[1:][fresh.any(axis=0)]
    if not ((unstuck<=c)&(unstuck>=c-.10)).any():return 'pausa'
    if not ((unstuck>c)&(unstuck<=c+.10)).any():return 'pausa'
    votes=0
    for v,z in zip(fresh,zones,strict=True):
        if np.mean(v[window])<.20:continue
        j=next((i for i,b in enumerate(z) if b<=.10),0)
        if j==0:continue
        tc=t[j-1]+(t[j]-t[j-1])*(z[j-1]-.10)/(z[j-1]-z[j])
        if abs(tc-c)<=.15:votes+=1
    return 'apoyo' if votes>=3 else 'zonas'

def support(times, zones, rgb, c):
    return evidence(times,zones,rgb,c)=='apoyo'

def addition(r):
    if r.get('old') or not r.get('x'):return False
    x,c=r['x'],r['t']
    if (r['state']!='estable' or r.get('light') is not False or r['follow']!='sin_patron'
        or r['spatial']!='sin_patron' or not r['longEnough']
        or set(r['limits'])-{'cruce_y_ajuste','color_repetido'}
        or not .5<=c<=10 or x[20] not in (0,1,2) or x[21:24]!=[1,1,0]
        or abs(x[12])>.055 or not 0<=x[16]<=.04 or not 0<=x[0]<=.30):return False
    threshold=.70 if c<=5 else (.90 if x[18]>=.30 else .76)
    return score(x,c)>=threshold and support(r['times'],r['z'],r['rgb'],c)
