"""Comprobaciones con la geometría oculta del simulador, solo después de inferir."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from auditar33 import identical
import json
import os
import sys
import cv2 as cv
import numpy as np

import simular33
from simular33 import Scene,motion
from rejilla34 import ROOT


def owner(xy,scene):
    h,w=scene.owner.shape
    # Coordenadas de centros de píxel de los fotogramas antes de reducirlos.
    p=np.rint((xy+.5)*[w/90,h/160]-.5).astype('i')
    return scene.owner[p[...,1].clip(0,h-1),p[...,0].clip(0,w-1)]


def check(r,s,bank,spatial=False):
    path=ROOT/'trazas'/bank/(r['key']+'.npz')
    with np.load(path) as old:
        if str(old['reason']):
            path=ROOT/'amplio'/bank/(r['key']+'.npz')
    if not path.is_file():
        return None
    with np.load(path) as f:
        if str(f['reason']):
            return None
        t=f['t']+float(f['onset'])-r['start']
        mask=t>=max(.50,r['release'])
        if not mask.any():
            raise ValueError('No hay cuadros expuestos')
        offset=motion(t[mask],r)*[1.,r['width']*160/(90*s.owner.shape[0])]
        xy=f['xy'][mask]-offset
        relative=f['t'][mask]
        rad=f['tip'][2]
        _,_,angle,dx,dy=f['pose']
    center=xy+[dx*rad,dy*rad]
    q=owner(center,s)
    h,w=s.owner.shape
    u,v=np.rint((center+.5)*[w/90,h/160]-.5).astype('i').T
    weight=s.footprint[v.clip(0,h-1),u.clip(0,w-1)]
    a,b=np.meshgrid(np.linspace(-.51,.51,5),np.linspace(-.48,.48,5))
    u,v=np.meshgrid(np.linspace(-.10,.10,4),np.linspace(-.10,.10,4))
    gx=(a.ravel()[:,None]+u.ravel()).ravel()
    gy=(b.ravel()[:,None]+v.ravel()).ravel()
    th=np.deg2rad(angle)
    p=np.column_stack([gx,gy])
    m=np.array([[np.cos(th),np.sin(th)],[-np.sin(th),np.cos(th)]])
    support=[]
    cells=[]
    for origin,delta in [(center,p@m),(xy+[0.,.13*rad],p)]:
        patch=owner(origin[:,None,:]+rad*delta,s)
        support.append((patch==s.target).mean(1))
        if spatial:
            uv=(origin[:,None,:]+rad*delta+.5)*[w/90,h/160]-.5
            ux,vy=np.moveaxis(np.rint(uv).astype('i'),-1,0)
            field=s.footprint[vy.clip(0,h-1),ux.clip(0,w-1)]
            cells.append(np.stack([patch==s.target,field>=.50,(patch>=0)&(patch!=s.target)],-1)
                         .reshape(len(q),25,16,3).mean(2))
    if spatial:
        return relative,np.stack(cells,1)
    return dict(center=bool(np.all(q==s.target)),neighbor=bool(np.any((q>=0)&(q!=s.target))),
                support=float(np.min(support)),frames=len(q),low=float(weight.min()),
                first=float(weight[0]),last=float(weight[-1]),inside=int(sum(weight>=.5)))


def geometry(r):
    # Solo durante la evaluación. Conservar el mapa real de la perturbación local
    # devuelto por el simulador y descartar los rayos que corresponden a otro dedo.
    records=[]
    palette=simular33.palette
    def capture(*a):
        p=palette(*a)
        records.append((p[0],p[-1]))
        return p
    simular33.palette=capture
    try:
        scene=Scene(r)
    finally:
        simular33.palette=palette
    assert scene.target==r['target']
    depth,weight=records[scene.target]
    scene.footprint=np.zeros_like(depth)
    scene.footprint[np.isfinite(depth)]=weight
    scene.footprint[scene.owner!=scene.target]=0.
    return scene


def one(items):
    scene=geometry(items[0])
    rows={r['kind']:r for r in items if not r['replica']}
    exact=identical(ROOT/'prueba'/'clips',rows['t4'],rows['t5'])
    return {r['key']:check(r,scene,'prueba') for r in items if r['T']},exact


def run():
    groups=defaultdict(list)
    for r in map(json.loads,(ROOT/'prueba'/'truth.jsonl').read_text().splitlines()):
        groups[r['seed']].append(r)
    points={}
    verified=[]
    with ProcessPoolExecutor(int(os.getenv('NCPU','3'))) as pool:
        for d,p in pool.map(one,groups.values()):
            points.update(d)
            verified.append(p)
    assert len(verified)==192
    out=dict(points=points,identical=sum(verified))
    (ROOT/'sitios.json').write_text(json.dumps(out,allow_nan=False))
    print('Prefijos idénticos',sum(verified))


if __name__=='__main__':
    run()
