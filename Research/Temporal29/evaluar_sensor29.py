"""Comprueba los prefijos decodificados y mide la sensibilidad a un cambio tardío."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys

import joblib
import cv2 as cv
from evaluar26 import read
import numpy as np

from sensor29 import NAME,CONFIG,LIGHT,DURATIONS,register,design
from banco29 import deficit
from integridad29 import cases
from evaluar29 import group_by_scene,table,summarize,export,ci

CONDITIONS=[light+str(k) for light in LIGHT for k in (0,1)]


def digest(path,r):
    if sha256(path.read_bytes()).hexdigest()!=r['hash']:
        raise ValueError('MP4 dañado')
    if r['control']:
        return None
    video=cv.VideoCapture(str(path))
    prefix=sha256()
    try:
        frames=int(round((r['onset']+3.)*r['cfg']['fps']))+1
        for _ in range(frames):
            ok,x=video.read()
            if not ok:
                raise ValueError('Video incompleto')
            prefix.update(x)
    finally:
        video.release()
    return prefix.hexdigest()


def verify(g,h,rows,groups):
    planned={r['key']:r for r in design()}
    prior_seeds,noise,hashes=set(),set(),set()
    for root in (h.parent/'r26',h.parent/'r27',h,g):
        for f in root.glob('*/truth.jsonl'):
            if f.parent==g/NAME:
                continue
            with f.open() as src:
                for line in src:
                    r=json.loads(line)
                    prior_seeds.add(r['cfg']['seed'])
                    noise.add(r.get('noiseSeed'))
                    hashes.add(r['hash'])
    seeds={r['cfg']['seed'] for r in rows}
    if len(seeds)!=len(groups) or len(groups)!=CONFIG[1] or seeds&prior_seeds:
        raise ValueError('Escenas repetidas o ausentes')
    for r in rows:
        t=r['cfg']['t90']
        if abs(deficit(t,r)-.10)>1.e-7 or r['hash'] in hashes:
            raise ValueError('T90 incorrecto o clip duplicado')
        hashes.add(r['hash'])
        if any(r[k]!=planned[r['key']][k] for k in ('exposure','cfg','moving','noiseSeed','variant',
                                                    'curve','camera','lit','noisy','equal','control')):
            raise ValueError('Intervención incorrecta')
        if r['group'][1]!=planned[r['key']]['group']:
            raise ValueError('Grupo incorrecto')
    with ThreadPoolExecutor(5) as pool:
        prefixes=dict(zip([r['key'] for r in rows],pool.map(lambda r:digest(g/NAME/'clips'/(r['key']+'.mp4'),r),rows),strict=True))
    count=0
    for group in groups:
        for tag in CONDITIONS:
            trio=[group[tag+str(i)] for i in range(3)]
            if tuple(r['cfg']['t90'] for r in trio)!=DURATIONS:
                raise ValueError('Tiempo alterado')
            shared={r['noiseSeed'] for r in trio}
            if len(shared)!=1 or len({prefixes[r['key']] for r in trio})!=1:
                raise ValueError('Los fotogramas iniciales de un trío difieren')
            shared.add(group[tag+'3']['noiseSeed'])
            if len(shared)!=2 or shared&noise:
                raise ValueError('Ruido compartido fuera del trío')
            noise.update(shared)
            count+=1
    return dict(trios=count,videos=len(rows),scenes=len(groups))


def slopes(groups,tags):
    # Con 6, 7,5 y 9 s, la pendiente de mínimos cuadrados con intercepto
    # dentro de cada escena es (lectura a 9 s - lectura a 6 s) / 3 s.
    usable=[g for g in groups if all('time29' in g[tag+str(k)]['p'] for tag in tags for k in range(3))]
    if not usable:
        return dict(n=0)
    n=len(usable)
    w=np.random.default_rng(29571).multinomial(n,np.full(n,1./n),10000)/n
    result=dict(n=n)
    values={}
    def summary(x):
        return dict(mean=round(float(x.mean()),5),ci=ci(w@x))
    for tag in tags:
        result[tag]={}
        for key in ('clean','combined','simple','time29','base','masa','rgb','doble','yema','color','par','cola'):
            p=np.array([[g[tag+str(k)]['p'][key] for k in range(3)] for g in usable])
            change=(p[:,2]-p[:,0])/3.
            result[tag][key]=dict(summary(change),ordered=int((np.diff(p,axis=1)>0).all(1).sum()))
            if key=='time29':
                values[tag]=change
    if len(tags)>1:
        lights=[light for light in LIGHT if light+'1' in tags and light+'0' in tags]
        result['noise']={k:summary(values[k+'1']-values[k+'0']) for k in lights}
        result['light']={k+str(i):summary(values[k+str(i)]-values['fija'+str(i)]) for k in lights[1:] for i in (0,1)}
    return result


def global_check(g,h,rows):
    # Diagnóstico posterior. La decisión temporal no puede anular la puerta
    # anterior. El umbral de rescate procede del modelo ya congelado de 26.
    old=read(g/NAME/'pred27.jsonl',len(rows))
    earlier=read(g/NAME/'anterior.jsonl',len(rows))
    common=[r for r in rows if r['exposure']=='global' and not r['control']]
    b=[old[r['key']] for r in common]
    stats=dict(n=len(b),admitted=sum('time29' in r['p'] for r in common),
               noInitial=sum(earlier[r['key']]['old'] is None for r in common),
               amplitude=sum(bool(r['amplitude']) for r in b))
    for key,file in [('score','contraste'),('chromatic','cromatico')]:
        _,cut=joblib.load(h.parent/'r26'/(file+'.joblib'))
        vals=np.array([r[key] for r in b])
        stats[key]=dict(threshold=float(cut),maximum=float(vals.max()),above=int((vals>cut).sum()))
    return stats


def evaluate(g,h,out):
    register()
    rows=cases(g,NAME)
    groups=group_by_scene(rows)
    params=json.loads((g/'modelo29.json').read_text())
    result=summarize(rows,NAME,params,(NAME,))
    result.update(integrity=verify(g,h,rows,groups),paired=slopes(groups,CONDITIONS),
                  trios={tag:slopes(groups,[tag]) for tag in CONDITIONS},
                  byCondition={tag:table([r for r in rows if r['variant'][:-1]==tag]) for tag in CONDITIONS})
    # Sin la deriva global, contraste exploratorio sobre las mismas escenas.
    result['fixedLocal']=slopes(groups,['fija0','fija1','local0','local1'])
    result['globalCheck']=global_check(g,h,rows)
    export(out/'Sensor.csv',rows,params)
    (out/'Sensor.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print('Sensor',result['integrity'],result['paired']['n'])


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))
