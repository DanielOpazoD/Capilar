"""Contrastar los PTS del MP4 con el tiempo de exposición de la imagen simulada."""
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import math
import os
from pathlib import Path
import sys

import av

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Research.Cobertura.evaluar import require


def timeline(row,pts):
    fps=int(row['fps'])
    release=float(row['release'])
    period=float(row.get('retencion',0))
    require(len(pts)==math.ceil((release+float(row['grabado']))*fps),'Cantidad de cuadros')
    err=max(abs(pts[j]-j/fps) for j in range(len(pts)))
    require(err<=1e-5,'Reloj de presentación')
    # Derivar las exposiciones por bordes de periodo con el reloj original.
    # Un fotograma congelado no representa una exposición en un instante nuevo.
    if period:
        boundary=release+.5
        frames=set(range(math.ceil(boundary*fps)))
        while boundary*fps<len(pts):
            frames.add(math.ceil(boundary*fps))
            boundary+=period
        active=sorted(i for i in frames if i<len(pts))
    else:
        active=range(len(pts))
    require(len(pts)-len(active)==int(row.get('copias',0)),'Copias programadas')
    result=dict(id=row['id'],cuadros=len(pts),exposiciones=len(active),error_pts=err,
                espera=None,previa=None,siguiente=None)
    if row['registro']!='control':
        at=release+float(row['t90'])
        if row['registro']=='completo':
            left=max(pts[i] for i in active if pts[i]<at)
            right=min(pts[i] for i in active if pts[i]>=at)
            require(right-left<=max(1/fps,period)+1/fps+1e-5,'Hueco de exposición')
            result.update(espera=right-at,previa=left,siguiente=right)
        else:
            require(pts[-1]<at,'Corte tardío')
    return result


def inspect(task):
    root,name,row=task
    path=root/'build'/name/(row['id']+'.mp4')
    with av.open(str(path)) as container:
        video=container.streams.video[0]
        require(len(container.streams)==1 and (video.cctx.width,video.cctx.height)==(162,288),'Formato')
        pts=sorted(float(p.pts*p.time_base) for p in container.demux(video) if p.pts is not None)
    try:
        return timeline(row,pts)
    except (ValueError,IndexError) as e:
        raise ValueError(str(path)+' '+str(e)) from e


def check(root,names):
    with ThreadPoolExecutor(int(os.getenv('THREADS',4))) as pool:
        for name in names:
            with (root/'build'/(name+'.csv')).open() as f:
                labels=list(csv.DictReader(f))
            frames=list(pool.map(inspect,[(root,name,l) for l in labels]))
            require(len({r['id'] for r in frames})==len(labels),'Repetición de clave')
            (root/(name+'.reloj.json')).write_text(json.dumps({r['id']:r for r in frames}))
            print(name,len(frames),sum(r['cuadros'] for r in frames),sum(r['exposiciones'] for r in frames),
                  max(r['error_pts'] for r in frames),flush=True)


if __name__=='__main__':
    check(Path(sys.argv[1]),sys.argv[2:] or ['pares','prueba','replica','largas','largas2','cruces','luces','repeticion'])
