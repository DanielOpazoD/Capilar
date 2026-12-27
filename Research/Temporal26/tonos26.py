"""Evaluación de representaciones de cámara sobre las mismas grabaciones."""
from pathlib import Path
import sys
import csv
import json
import joblib
import numpy as np
import torch
from evaluar26 import read,join,performance,group_by_scene,bootstrap,contrasts,split_check
from contraste26 import COUNTS,predictions,METHODS
from confirmar26 import decide
from lector26 import bundle,combine,infer,run

COUNTS['sensores']=(96,960)
KEYS=(*METHODS,'tone')


def merge(p,b,shift,alternate,limit):
    old=p.get('candidate')
    if alternate is None:
        return old
    if old is not None:
        return .5*(old+alternate)
    if p.get('old') is not None or p.get('chromatic',0.)<=limit:
        return None
    if 'net' not in p or abs(b-shift)>=.5 or abs(b-p['net'])>=.5:
        return None
    return alternate


def predict(w,s):
    _,cut=joblib.load(w/'cromatico.joblib')
    n=COUNTS[s][1]
    raw=read(w/s/'doble.jsonl',n)
    tone=read(w/s/'respuesta.jsonl',n)
    if raw.keys()!=tone.keys() or any(v['hash']!=tone[k]['hash'] for k,v in raw.items()):
        raise ValueError('Correspondencia de entradas')
    with np.load(w/(s+'-respuesta.npz')) as data:
        keys=data['keys']
        first=infer(data['x'],bundle(w))[0]
        second=infer(data['x'],bundle(w/'duracion'))[0]
    if len(set(keys))!=len(keys) or set(keys)!={k for k,v in tone.items() if 'old' in v}:
        raise ValueError('Faltan tonos')
    for k,p in raw.items():
        if 'candidate' in p:
            p['tone']=p['candidate']
    for k,f,c in zip(keys,first,second):
        p=raw[k]
        b=decide(combine(f,tone[k]['old']),c)
        alt=b.get('candidate')
        if alt is not None:
            p['adjusted']=alt
        result=merge(p,c['net'],f['net'],alt,cut)
        if result is not None:
            p['tone']=result
    with (w/s/'tono.jsonl').open('x') as out:
        for r in raw.values():
            print(json.dumps(r,allow_nan=False),file=out)


def report(rows):
    extra=[r for r in rows if 'tone' in r['p'] and 'candidate' not in r['p']]
    common=[r for r in rows if 'candidate' in r['p']]
    return dict(total={k:performance(rows,k) for k in (*KEYS,'adjusted')},
                matched={k:performance(common,k) for k in ('old','candidate','tone')},
                rescue=performance(extra,'tone'))


def evaluate(w,output):
    split_check(w)
    rs=join(w,'sensores','tono')
    groups=group_by_scene(rs)
    data=report(rs)
    data['camera']={c:report([r for r in rs if r['camera']==c]) for c in sorted({r['camera'] for r in rs})}
    data['variant']={v:report([r for r in rs if r['variant']==v]) for v in sorted({r['variant'] for r in rs})}
    data['change']=bootstrap(groups,'old','tone')
    data['changeB']=bootstrap(groups,'candidate','tone')
    data['pairs']={k:contrasts(groups,k,KEYS) for k in KEYS}
    data['available']={k:contrasts(groups,k,[k]) for k in KEYS}
    data['development']={s:report(join(w,s,'tono')) for s in ['camaras','prueba','externo','replica']}
    with (output/'Sensores.csv').open('w',newline='',encoding='utf-8-sig') as file:
        writer=csv.writer(file)
        writer.writerow(['escena','id','perfil','guante','vecino','variante','control','T90_s',
                         'T25_s','T26A_s','T26B_s','T26C_s','T26D_s','T_solo_tono_s','sha256'])
        for r in rs:
            c,p=r['cfg'],r['p']
            writer.writerow([r['group']+1,r['key'],r['camera'],int(c['glove']),int(c['neighbor']),
                             r['variant'],int(r['control']),None if r['control'] else c['t90'],
                             *[p.get(k) for k in (*KEYS,'adjusted')],r['hash']])
    (output/'Sensores.json').write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
    print(data['total'],data['rescue'],data['change'],data['changeB'])
    for k in KEYS:
        print(k,[v['medianAbs'] for v in data['pairs'][k].values()])
    for k,v in data['camera'].items():
        print(k,v['total']['old'],v['total']['tone'])


if __name__=='__main__':
    torch.set_num_threads(4)
    w,dest=map(Path,sys.argv[1:3])
    if '--generar' in sys.argv:
        run(w,'sensores')
        predictions(w,'sensores')
        for s in ['prueba','externo','replica','camaras','sensores']:
            predict(w,s)
    evaluate(w,dest)
