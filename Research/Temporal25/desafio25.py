"""Prueba de estrés posterior. No modifica el modelo ni sus decisiones."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys
import numpy as np
import banco25
from evaluar25 import pair,quantile,mean
from confirmar25 import read

pose_base = banco25.pose
envelopes_base = banco25.envelopes


def pose_extra(t,row):
    if row['stress']=='base':
        return pose_base(t,row)
    # Aceleración variable y un único desplazamiento al volver a apoyar el dedo.
    u = max(0,t)
    h,rot = pose_base(u+.23*np.sin(u*3.8),row)
    h += np.array([.9,-.4,.25])*np.exp(-((u-2.8)/.6)**2)
    return h,rot


def envelopes_extra(t,row):
    b,g,h = envelopes_base(t,row)
    if row['stress']=='brillo':
        u = max(0,t)
        # Variación no monótona del segundo haz sin tocar la perfusión.
        return b,g*(1+.16*np.sin(u*4.4+.45*u*u)),h+.44*np.exp(-((u-3.8)/.72)**2)
    return b,g,h


def render(job):
    folder,group = job
    banco25.pose,banco25.envelopes = pose_extra,envelopes_extra
    try:
        return banco25.render_group((folder,group))
    finally:
        banco25.pose,banco25.envelopes = pose_base,envelopes_base


def generate(w):
    folder = w/'desafio'/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    banco25.SETS['desafio'] = (25007,32)
    jobs = {}
    for row in banco25.design('desafio'):
        if row['variant'] not in ('lento','nuloLento'):
            continue
        for stress in ('base','movimiento','brillo'):
            k = sha256((row['key']+stress).encode()).hexdigest()[:18]
            jobs.setdefault((row['group'],stress),[]).append(dict(row,key=k,stress=stress,alternate=True))
    with ProcessPoolExecutor(6) as pool,(folder.parent/'truth.jsonl').open('x') as out:
        for rows in pool.map(render,((folder,g) for g in jobs.values())):
            for row in rows:
                print(json.dumps(row),file=out,flush=True)


def score(w):
    data = read(w,'desafio')
    if len(data)!=192:
        raise ValueError('Prueba incompleta')
    seen = {r['cfg']['seed'] for s in ('aprender','serie','confirmar','calibrar','prueba','replica','piloto')
            for r in map(json.loads,(w/s/'truth.jsonl').read_text().splitlines())}
    if any(r['cfg']['seed'] in seen for r in data):
        raise ValueError('Semillas repetidas')
    refs = {r['group']:r['p'] for r in data if r['stress']=='base' and not r['control']}
    results = {}
    for name in ['base','movimiento','brillo']:
        group = [r for r in data if r['stress']==name]
        result = pair(group,None)
        deltas = [abs(refs[r['group']]['value']-r['p']['value']) for r in group
                  if not r['control'] and r['p'].get('value') and refs[r['group']].get('value')]
        results[name] = dict(result,common=len(deltas),medianShift=quantile(deltas))
    return results


if __name__=='__main__':
    w = Path(sys.argv[1])
    if len(sys.argv)==2:
        generate(w)
    else:
        results = score(w)
        print(results)
        Path(sys.argv[2]).write_text(json.dumps(results,indent=2)+'\n')
