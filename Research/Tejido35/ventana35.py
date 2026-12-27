"""Coste de exigir el horizonte de estudio. Solo diagnóstico en familias nuevas."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile

import cv2 as cv
import numpy as np
import torch
from analizar35 import read,protect
from laboratorio35 import ROOT,report,save
from simular35 import design,Moving

TIMES=(12,15,18,'completo')


def run_family(seed):
    torch.set_num_threads(1)
    control=seed>=791001
    chosen=('foco','doble') if control else ('rapido' if seed%2 else 'medio','largo','c')
    rows=list(design(seed,'reto' if control else 'examen'))
    scene=Moving(rows[0])
    result=[]
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        for r in rows:
            if r['kind'] not in chosen:
                continue
            data=scene.render(r,folder)
            source=folder/(r['key']+'.mp4')
            case=dict(group=seed,key=r['key'],kind=r['kind'],T=r['T'] or 0.,
                      source=data['sha256'],results={})
            for end in TIMES:
                path=folder/'input.mp4'
                if end=='completo':
                    path=source
                else:
                    count=round((r['start']+end)*r['fps'])+1
                    subprocess.run(['ffmpeg','-v','error','-y','-nostdin','-i',str(source),
                                    '-frames:v',str(count),'-c:v','copy',str(path)],check=True)
                    v=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
                    try:
                        if int(v.get(cv.CAP_PROP_FRAME_COUNT))!=count or abs(v.get(cv.CAP_PROP_FPS)-r['fps'])>.001:
                            raise ValueError('Corte incorrecto')
                    finally:
                        v.release()
                out,_=read(path,full_window=False)
                case['results'][str(end)]=dict(raw=out.get('t90_s'),safe=protect(out).get('t90_s'),
                                               digest=sha256(path.read_bytes()).hexdigest())
            result.append(case)
    return result


def run():
    seeds=[790001+i//2+(i%2)*1000 for i in range(96)]
    target=ROOT/'ventana.jsonl'
    groups=set()
    if target.exists():
        groups={json.loads(s)[0]['group'] for s in target.read_text().splitlines()}
    jobs=[s for s in seeds if s not in groups]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool,target.open('a') as f:
        for i,group in enumerate(pool.map(run_family,jobs),1):
            print(json.dumps(group,allow_nan=False),file=f,flush=True)
            if i%8==0:
                print(i,len(jobs),flush=True)
    rows=[r for a in target.read_text().splitlines() for r in json.loads(a)]
    assert {r['group'] for r in rows}==set(seeds) and len(rows)==240
    assert len({o['digest'] for r in rows for o in r['results'].values()})==len(rows)*len(TIMES)
    table={}
    for t in map(str,TIMES):
        used=[dict(T=r['T'],**{k:y for k,y in r['results'][t].items() if y is not None},
                   full=r['results']['completo']['raw']) for r in rows]
        common=[r for r in used if r['full'] is not None and 'raw' in r and r['T']]
        table[t]={'byMode':{k:report(used,k) for k in ('raw','safe')},
                  'slow':report([r for r in used if r['T']>=6.],'raw'),
                  'paired':{k:report(common,k) for k in ('full','raw')},
                  'newAlarms':sum(not r['T'] and r['full'] is None and 'raw' in r for r in used)}
    save(ROOT/'ventana.json',table)


if __name__=='__main__':
    run()
