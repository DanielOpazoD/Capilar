"""Comprobaciones con la geometría oculta del simulador, solo después de inferir."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import groupby
import json
import os
import sys
import cv2 as cv
import numpy as np

from simular33 import Scene,motion,ROOT


def owner(xy,scene):
    h,w=scene.owner.shape
    # Coordenadas de centros de píxel de los fotogramas antes de reducirlos.
    p=np.rint((xy+.5)*[w/90,h/160]-.5).astype('i')
    return scene.owner[p[...,1].clip(0,h-1),p[...,0].clip(0,w-1)]


def check(r,s,bank):
    with np.load(ROOT/'trazas'/bank/(r['key']+'.npz')) as f:
        if str(f['reason']):
            return None
        t=f['t']+float(f['onset'])-r['start']
        mask=t>=max(.50,r['release'])
        if not mask.any():
            raise ValueError('No hay cuadros expuestos')
        offset=motion(t[mask],r)*[1.,r['width']*160/(90*s.owner.shape[0])]
        xy=f['xy'][mask]-offset
        rad=f['tip'][2]
        _,_,angle,dx,dy=f['pose']
    center=xy+[dx*rad,dy*rad]
    q=owner(center,s)
    a,b=np.meshgrid(np.linspace(-.51,.51,5),np.linspace(-.48,.48,5))
    u,v=np.meshgrid(np.linspace(-.10,.10,4),np.linspace(-.10,.10,4))
    gx=(a.ravel()[:,None]+u.ravel()).ravel()
    gy=(b.ravel()[:,None]+v.ravel()).ravel()
    th=np.deg2rad(angle)
    p=np.column_stack([gx,gy])
    m=np.array([[np.cos(th),np.sin(th)],[-np.sin(th),np.cos(th)]])
    support=[]
    for origin,delta in [(center,p@m),(xy+[0.,.13*rad],p)]:
        patch=owner(origin[:,None,:]+rad*delta,s)
        support.append((patch==s.target).mean(1))
    return dict(center=bool(np.all(q==s.target)),neighbor=bool(np.any((q>=0)&(q!=s.target))),
                support=float(np.min(support)),frames=len(q))


def identical(folder,a,b):
    video=[cv.VideoCapture(str(folder/(r['key']+'.mp4')),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1]) for r in (a,b)]
    n=int(np.floor((a['start']+a['knot'])*a['fps']))+1
    try:
        for j in range(n):
            ok1,x=video[0].read()
            ok2,y=video[1].read()
            if not (ok1 and ok2) or not np.array_equal(x,y):
                return False
    finally:
        for v in video:
            v.release()
    return True


def process(args):
    bank,group=args
    s=Scene(group[0])
    v={}
    for r in group:
        if r['T'] is not None:
            v[r['key']]=check(r,s,bank)
    pair=None
    if bank=='lento':
        a,b=group[:2]
        assert (a['kind'],b['kind'])==('base','tardia')
        pair=identical(ROOT/bank/'clips',a,b)
    return v,pair


def audit(bank):
    manifest=ROOT/bank/'truth.jsonl'
    groups=defaultdict(list)
    for r in map(json.loads,manifest.read_text().splitlines()):
        groups[r['seed']].append(r)
    out={}
    pairs=[]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        for data,pair in pool.map(process,[(bank,g) for g in groups.values()]):
            out.update(data)
            if pair is not None:
                pairs.append(pair)
    report=dict(points=out,pairs=pairs)
    (ROOT/(bank+'-audit.json')).write_text(json.dumps(report,allow_nan=False))


if __name__=='__main__':
    for bank in sys.argv[1:]:
        audit(bank)
