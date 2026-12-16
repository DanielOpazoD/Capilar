"""Seguimiento del fallo detectado en 27C con controles de otras semillas."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json
import sys
import numpy as np
from conjunto27 import analyze
from gemelos27 import twin,TYPES,SETS,SPLIT,CONFIG
from evaluar26 import performance,read,q


def one(path):
    with np.load(path) as f:
        o=dict(f)
    return path.stem,str(o['digest']),analyze(o,True).get('joint')


def family(i):
    rows=[]
    for kind in TYPES:
        o,r=twin(i,kind)
        a=analyze(o)
        b=analyze(o,True)
        r['p']=dict(joint=a.get('joint'),smooth=b.get('joint'),raw=a.get('explained',0.),
                    new=b.get('explained',0.),color=b.get('colorInformation',1.))
        rows.append(r)
    return rows


def check(z,pool,s):
    _,n,m=CONFIG if s==SPLIT else SETS[s]
    data=read(z/s/'truth.jsonl',n*m)
    baseline=read(z/(s+'-conjunto.jsonl'),n*m)
    files=sorted((z/s/'cache').glob('*.npz'))
    if len(files)!=len(data):
        raise ValueError('Banco incompleto')
    for k,h,t in pool.map(one,files,chunksize=8):
        if h!=data[k]['hash'] or baseline[k]['hash']!=h:
            raise ValueError('Identidad de video incorrecta')
        data[k]['p']=dict(joint=baseline[k].get('joint'),smooth=t)
    return summary(data.values())


def summary(rows):
    return {k:performance(rows,k) for k in ['joint','smooth']}


def evaluate(z,out):
    with ProcessPoolExecutor(6) as pool:
        # Ninguna semilla coincide con las primeras 120 familias.
        rows=[r for group in pool.map(family,range(1000,1120),chunksize=3) for r in group]
        report={}
        for key in TYPES:
            rr=[r for r in rows if r['variant']==key]
            report[key]=dict(summary(rr),raw=q([r['p']['raw'] for r in rr]),new=q([r['p']['new'] for r in rr]),
                             color=q([r['p']['color'] for r in rr]))
        print('Gemelos nuevos',report,flush=True)
        for s in ['examen','interferencia','reto',SPLIT]:
            report[s]=check(z,pool,s)
            print(s,report[s],flush=True)
    (out/'Suavizado.json').write_text(json.dumps(report,indent=2,allow_nan=False,ensure_ascii=False)+'\n')


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:3]))
