"""Medir el efecto aislado de la cámara y la concordancia entre detectores."""
from pathlib import Path
import csv
import json
import sys
import joblib
import numpy as np
import torch
from confirmar26 import COUNTS,decide
from evaluar26 import read,join,q,avg,group_by_scene,performance,split_check
from lector26 import run,infer,bundle
from evidencia26 import rescue,extract,scores

COUNTS['camaras']=(80,1120)
METHODS=('old','value','candidate','dual')


def amplitude(obs):
    t=obs['t']
    v=obs['aligned']
    d=np.median(v[t<t[0]+.21],axis=0)-np.median(v[t>=t[-1]-1.4],axis=0)
    return bool(np.median(np.max(abs(d),axis=1))>=3.)


def predictions(root,s):
    earlier=read(root/s/'pred.jsonl',COUNTS[s][1])
    _,limit=joblib.load(root/'contraste.joblib')
    models,cutoff=joblib.load(root/'cromatico.joblib')
    keys,hashes,x=extract(root,s)
    cs=scores(models,x)
    with np.load(root/(s+'.npz')) as data:
        if not np.array_equal(keys,data['keys']) or not np.array_equal(hashes,data['hashes']):
            raise ValueError('Orden inconsistente entre vistas')
        cond=infer(data['x'],bundle(root/'duracion'))[0]
    if len(set(keys))!=len(keys) or len(cond)!=len(keys) or len(cs)!=len(keys):
        raise ValueError('Conjunto incompleto')
    for k,h,r,u in zip(keys,hashes,cond,cs):
        p=earlier[k]
        if h!=p['hash']:
            raise ValueError('Huella')
        b=decide(p,r)
        p.update(b,chromatic=float(u))
        v=rescue(p,b,r,p.get('score',0.),limit,float(u),cutoff)
        if v is not None:
            with np.load(root/s/'cache'/(k+'.npz')) as f:
                if amplitude(f):
                    p.update(dual=v)
    with (root/s/'doble.jsonl').open('x') as f:
        for p in earlier.values():
            print(json.dumps({k:v for k,v in p.items() if k!='curve'},allow_nan=False),file=f)


def metrics(rows):
    groups=group_by_scene(rows)
    extra=[r for r in rows if 'dual' in r['p'] and 'candidate' not in r['p']]
    return dict(total={k:performance(rows,k) for k in METHODS},rescued=performance(extra,'dual'),
                acceptedControls=[[r['group'],r['variant']] for r in rows if r['control'] and 'dual' in r['p']],
                reflection={k:contrasts_basic(groups,k) for k in METHODS})


def contrasts_basic(groups,k):
    pairs=[(g['rapido']['p'].get(k),g['lento']['p'].get(k)) for g in groups]
    diffs=[abs(b-a) for a,b in pairs if a is not None and b is not None]
    return dict(n=len(diffs),medianAbs=q(diffs),meanAbs=avg(diffs))


def paired(rows,k):
    scenes={}
    for r in rows:
        scenes.setdefault((r['group'],r['variant']),{})[r['camera']]=r
    if len(scenes)!=80*7:
        raise ValueError('Faltan pares de cámara')
    diff=[]
    losses=adds=signals=0
    for g in scenes.values():
        a,b=g['desconocida'],g['variable']
        if any(a[key]!=b[key] for key in ('group','cfg','variant','onset','gloss','source','truthXY','rate',
                                           'stress','alternate','strength','control')):
            raise ValueError('Intervenciones no comparables')
        if a['control']:
            continue
        signals+=1
        l,r=a['p'].get(k),b['p'].get(k)
        losses+=int(l is not None and r is None)
        adds+=int(l is None and r is not None)
        if l is not None and r is not None:
            diff.append(abs(l-r))
    return dict(signals=signals,lost=losses,gained=adds,shared=len(diff),medianChange=q(diff),p90=q(diff,.9))


def export(rows,path):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['escena','id','balance_variable','variante','control','T90_s','T25_s','T26A_s','T26B_s',
                    'T26C_s','rescate','evidencia_temporal','evidencia_color','sha256'])
        for r in rows:
            p=r['p']
            w.writerow([r['group']+1,r['key'],int(r['camera']=='variable'),r['variant'],int(r['control']),
                        None if r['control'] else r['cfg']['t90'],*[p.get(k) for k in METHODS],
                        int('dual' in p and 'candidate' not in p),p.get('score'),p.get('chromatic'),r['hash']])


def evaluate(w,output):
    split_check(w)
    rows=join(w,'camaras','doble')
    result={'pares':{k:paired(rows,k) for k in METHODS}}
    for camera in ('desconocida','variable'):
        group=[r for r in rows if r['camera']==camera]
        result[camera]=metrics(group)
        print(camera,result[camera]['total'],result[camera]['rescued'])
    for s in ['prueba','externo','replica']:
        result[s]=metrics(join(w,s,'doble'))
        print(s,result[s]['rescued'])
    print(result['pares'])
    export(rows,output/'Camaras.csv')
    (output/'Camaras.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


if __name__=='__main__':
    torch.set_num_threads(4)
    w,dst=map(Path,sys.argv[1:3])
    if '--generar' in sys.argv:
        run(w,'camaras')
        for s in ['prueba','externo','replica','camaras']:
            predictions(w,s)
    evaluate(w,dst)
