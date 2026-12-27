"""Auditoría aparte de las dos cuadrículas de color. Nunca participa en la predicción."""
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
import csv
import json
import sys

import cv2 as cv
import numpy as np
from banco32 import translation,Hand
from seguir32 import sample,load,pose,localize,anchor,observe_samples


def grid(roll,r):
    a,b = np.meshgrid(np.linspace(-.51,.51,5),np.linspace(-.48,.48,5))
    u,v = np.meshgrid(np.linspace(-.10,.10,4),np.linspace(-.10,.10,4))
    x = a.ravel()[:,None]+u.ravel()
    y = b.ravel()[:,None]+v.ravel()
    theta = np.radians(roll)
    rot = np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
    return r*(np.column_stack([x.ravel(),y.ravel()])@rot.T)


def audit(r,work):
    frames = sample(work/'previa0'/'clips'/(r['key']+'.mp4'))
    z = localize(frames,load(work/'partes32.pt'))
    tip = anchor(frames[1][-1],z)
    o = observe_samples(frames,pose(work.parent/'r24'),anchor=tip)
    radius = o['tip'][2]
    time = o['t']+o['onset']-r['start']
    ids = np.flatnonzero(time>=.5-1.e-6)
    end = float(r['testigo'])+o['onset']-r['start']
    nearest = ids[np.argmin(abs(time[ids]-end))]
    ids = ids[ids<=nearest]
    assert len(ids) and abs(time[nearest]-end)<=.11
    h = Hand(r['seed'])
    owner = h.owner==r['target']
    masks = np.stack([owner,h.pad&owner,(h.owner>=0)&~owner,h.owner<0],axis=2).astype('f')
    motion = translation(time,h,r['kind'])
    centers = o['xy']+radius*o['pose'][3:5]
    err = centers-motion-h.centers[r['target']]
    assert np.isclose(np.linalg.norm(err[ids],axis=1).max(),float(r['final32_t90_max']),atol=1.e-4)
    out = dict(key=r['key'],first=float(time[ids[0]]),gap=float(np.diff(time[ids]).max(initial=0)),
               shift=float(np.linalg.norm(err[ids[0]]-err[ids[-1]])),
               margin=float(abs(time[ids[-1]]-end)),n=len(ids))
    for name,xy,roll in [('pose',centers,o['pose'][2]),('central',o['xy']+radius*np.array([0.,.13]),0)]:
        # Misma malla de 25 parches de 4 × 4. Las máscaras geométricas se
        # interpolan en la superficie antes de desenfoque, sensor y compresión.
        q = xy[:,None,:]+grid(roll,radius)[None]
        coords = (q.clip([0.,0.],[89.,159.])-motion[:,None])[ids].astype('f')
        v = cv.remap(masks,coords,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        per = v.mean(1)
        out[name] = dict(pad=float(per[:,1].mean()),minPad=float(per[:,1].min()),
                         minOwner=float(per[:,0].min()),neighbor=float(per[:,2].max()),
                         outside=float(per[:,3].max()))
        # Coste de la oclusión al principio, incluyendo muestras que aún no
        # entran en la ventana evaluable de continuidad.
        covered = []
        for i in np.flatnonzero(time<h.duration):
            op = h.operator(r['target'],max(0.,time[i]/h.duration))[0].astype('f')
            loc = (q[i]-motion[i]).astype('f')[None]
            covered.append(float(cv.remap(op,loc,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE).mean()))
        out[name]['operator'] = max(covered,default=0.)
    return out


def summarize(work,out):
    info = {r['key']:r for r in map(json.loads,(work/'previa0'/'truth.jsonl').read_text().splitlines())}
    with (out/'Testigo.csv').open(encoding='utf-8-sig') as f:
        jobs = [dict(info[r['key']],testigo=r['testigo'],final32_t90_max=r['final32_t90_max'])
                for r in csv.DictReader(f) if r['testigo']]
    with ProcessPoolExecutor(8) as p:
        rows = list(p.map(partial(audit,work=work),jobs,chunksize=3))
    def percentiles(vals):
        return np.quantile(vals,[.5,.95,1]).tolist()
    report = {k:percentiles([r[k] for r in rows]) for k in ['first','gap','shift','margin','n']}
    report['lecturas'] = len(rows)
    for name in ['pose','central']:
        q = [r[name] for r in rows]
        report[name] = dict(mediaPulpejo=float(np.mean([d['pad'] for d in q])),
            siempre95=sum(d['minPad']>=.95 for d in q),siempre99=sum(d['minPad']>=.99 for d in q),
            vecino01=sum(d['neighbor']>.01 for d in q),fondo01=sum(d['outside']>.01 for d in q),
            operador01=sum(d['operator']>.01 for d in q),operador10=sum(d['operator']>.10 for d in q))
    report['ambas95'] = sum(min(r[n]['minPad'] for n in ['pose','central'])>=.95 for r in rows)
    report['algunaVecino01'] = sum(max(r[n]['neighbor'] for n in ['pose','central'])>.01 for r in rows)
    (out/'Soporte.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')
    (work/'soporte-detalle.json').write_text(json.dumps(rows,allow_nan=False))
    print(report)


if __name__=='__main__':
    summarize(*map(Path,sys.argv[1:]))
