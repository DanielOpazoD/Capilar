"""Auditar la retirada y la causa de cada abstención sin modificar predicciones."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
import lector24
from evaluar26 import join,read,avg,q
from protegido25 import protected


def locate(job):
    path,reason = job
    with np.load(path) as f:
        o = dict(f)
    if reason!='sin lectura 24':
        return reason
    if 'pose' not in o:
        return 'localización'
    if 't' not in o or o['t'][-1]<10 or o['t'][0]>.85:
        return 'tiempo'
    if float(o['vote'])<.72:
        return 'sin evidencia'
    gain = lector24.camera(o['shaft']/255.,o['background']/255.,o['t']>=o['t'][-1]-1.5)
    d = lector24.measure(o['t'],o['aligned']/255.,gain,lector24.MODEL)
    if 'value' in d:
        raise ValueError('Discrepancia entre los dos cálculos de aceptación')
    return d['reason']


def analyze(root,part,pool):
    from confirmar26 import COUNTS
    folder = root/part
    rows = join(root,part,'segunda')
    old = read(folder/'anterior.jsonl',COUNTS[part][1])
    jobs,errors,errorsAll,flat,control = [],[],[],[],[]
    veto,missing = 0,0
    for r in rows:
        path = folder/'cache'/(r['key']+'.npz')
        p = r['p']
        if r['control']:
            if 'candidate' in p:
                control.append([r['group'],r['variant'],p['candidate']])
            continue
        if p['old'] is None:
            jobs.append((path,old[r['key']]['why']))
        elif 'candidate' not in p:
            veto += 1
        with np.load(path) as f:
            if 'onset' not in f:
                missing += 1
                continue
            delta = abs(float(f['onset'])-r['onset'])
            errorsAll.append(delta)
            if 'candidate' in p:
                errors.append(delta)
                fixed = np.broadcast_to(f['aligned'][-1],f['aligned'].shape)
                frozen = dict(t=f['t'],aligned=fixed,baseline=f['baseline'])
                flat.append(protected(frozen,None,None)['reason'])
    return dict(reasons=dict(Counter(pool.map(locate,jobs,chunksize=8))),veto=veto,
                missingOnset=missing,onsetTracked=len(errorsAll),medianAll=q(errorsAll),p90All=q(errorsAll,.9),
                kept=len(errors),median=q(errors),p90=q(errors,.9),overHalf=sum(t>.5 for t in errors),
                flat=dict(Counter(flat)),falsePositive=control)


if __name__=='__main__':
    w,a,dst = map(Path,sys.argv[1:4])
    with ProcessPoolExecutor(5,initializer=lector24.init,initargs=(a,)) as pool:
        data={s:analyze(w,s,pool) for s in ['prueba','externo','replica']}
    (dst/'Diagnostico.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    for s,r in data.items():
        print(s,r)
