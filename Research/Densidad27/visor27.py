"""Visor sin red. Coordenadas procedentes del registro y curvas de los testigos."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import base64
import csv
import json
import sys
import numpy as np
from evaluar26 import read,group_by_scene
from optica27 import decompose,valid
from perfil27 import cross_reference
from veto27 import SETS
from evaluar27 import reference

NAMES={'examen':'Examen','interferencia':'Laboratorio','reto':'Focos'}
CHOICES={'examen':['ab','ba','limpio','igual','ceroA','ceroB','ceroLocal'],
         'interferencia':['limpio','falange','punta','nuloLimpio','nuloFalange','nuloPunta'],
         'reto':['foco','nulo','limpio']}


def record(job):
    folder,row,p=job
    k=row['key']
    video=base64.b64encode((folder/'clips'/(k+'.mp4')).read_bytes()).decode('ascii')
    result=dict(src='data:video/mp4;base64,'+video,old=p.get('dual'),new=p.get('combined'),safe=p['safe'],strict=p['strict'],
                real=None if row['control'] else row['cfg']['t90'],onset=row['onset'],gloss=row['gloss'])
    with np.load(folder/'cache'/(k+'.npz')) as f:
        o=dict(f)
    if not valid(o):
        return result
    s=decompose(o)
    before,after=cross_reference(o,s,series=True)
    t=o['t']+float(o['onset'])-row['onset']
    coords=np.column_stack([t,o['xy'],before,after])
    result.update(points=np.round(coords,4).tolist(),r=float(o['tip'][2]),pose=o['pose'][2:].tolist(),
                  rms=p['check'])
    return result


def make(z,out,split):
    folder=z/split
    _,n,m=SETS[split]
    rows=read(folder/'truth.jsonl',n*m)
    preds=read(folder/'pred27.jsonl',n*m)
    stats=json.loads((out/'Focos.json').read_text())[split]
    stats['witness']=reference([dict(p=p) for p in preds.values()])
    with (out/'Focos.csv').open(encoding='utf-8-sig') as f:
        for item in csv.DictReader(f):
            if item['serie']!=split:
                continue
            p=preds[item['id']]
            if item['sha256']!=p['hash'] or p['hash']!=rows[item['id']]['hash']:
                raise ValueError('Video y resultado no coinciden')
            for tag,col in [('safe','tiempo27B_s'),('strict','tiempo_estricto_s')]:
                p[tag]=float(item[col]) if item[col] else None
    groups=group_by_scene(rows.values())
    choices=CHOICES[split]
    jobs=[(folder,g[v],preds[g[v]['key']]) for g in groups for v in choices]
    with ProcessPoolExecutor(5) as pool:
        clips=list(pool.map(record,jobs,chunksize=5))
    scenes=[]
    for i,g in enumerate(groups):
        row=g[choices[0]]
        c=row['cfg']
        scenes.append(dict(camera=row['camera'],glove=c['glove'],neighbor=c['neighbor'],
                           fps=c['fps'],movies=clips[i*m:i*m+m]))
    obj=dict(names=choices,split=split,scenes=scenes,stats=stats)
    txt=json.dumps(obj,allow_nan=False,ensure_ascii=False,separators=(',',':'))
    html=Path(__file__).with_name('visor27.html').read_text()
    (out/(NAMES[split]+'.html')).write_text(html.replace('/*DATA*/',txt))
    print(split,len(clips),flush=True)


if __name__=='__main__':
    for s in sys.argv[3:] or NAMES:
        make(Path(sys.argv[1]),Path(sys.argv[2]),s)
