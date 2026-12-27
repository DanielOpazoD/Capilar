"""Anexo experimental con desplazamiento estimado sin consultar el par vecino."""
import argparse
import json
from pathlib import Path

import cv2 as cv
import numpy as np

from recodificar262 import geometry, sample, perturbation, from_video

cv.setNumThreads(1)


class Tracker:
    def __init__(self, gray, center, axis):
        self.anchor = gray
        uv = np.stack(np.meshgrid(np.linspace(-.4,.4,5),np.linspace(-.35,.85,7)),axis=-1)
        self.points = ((center + uv.reshape(-1,2) @ np.array([[axis[1],-axis[0]],axis]))
                       / 3).astype("f")
        self.diameter = float(np.linalg.norm(axis))

    def displacement(self, gray):
        kwargs = dict(winSize=(17,17),maxLevel=2)
        points, fwd, _ = cv.calcOpticalFlowPyrLK(self.anchor,gray,self.points,None,**kwargs)
        reverse, back, _ = cv.calcOpticalFlowPyrLK(gray,self.anchor,points,None,**kwargs)
        ok = (fwd[:,0]>0)&(back[:,0]>0)&(np.linalg.norm(reverse-self.points,axis=1)<1)
        if ok.sum()<12:
            return None
        shift = 3*(points-self.points)
        center = np.median(shift[ok],axis=0)
        ok &= np.linalg.norm(shift-center,axis=1)<.05*self.diameter
        if ok.sum()<12:
            return None
        return np.rint(np.median(shift[ok],axis=0)).astype(int)


def local_texture(image):
    # Derivada espacial normalizada. Separa cambios de intensidad lenta del
    # relieve fino. Se ignora el rojo para no depender de los valores recortados.
    gray = cv.addWeighted(image[..., 0], .4, image[..., 1], .6, 0).astype("f")
    hp = gray - cv.GaussianBlur(gray,(0,0),2.5)
    return np.clip(128 + 40*hp/np.sqrt(cv.blur(hp*hp,(15,15)) + 9),0,255).astype("u1")


def measure(path, mark=None, geo=None, texture=False):
    if geo is not None:
        center, axis = np.asarray(geo["center"]), np.asarray(geo["axis"])*3.7
    trackers, stamps, error, signals = [], [], [], []
    first = None
    for f, (t, frame) in enumerate(from_video(path, mark is not None)):
        if first is None:
            first = t
        if mark is not None and not f:
            center,axis = geometry(frame,mark)
        if geo is not None and t-first < geo["release"]+.42:
            continue
        i = len(stamps)
        stamps.append(t-first)
        delta = perturbation(i,np.linalg.norm(axis))
        h,w = frame.shape[:2]
        if texture:
            small = local_texture(cv.resize(frame,(w//3,h//3),interpolation=cv.INTER_AREA))
        else:
            small = cv.resize(frame[:,:,1], (w//3,h//3), interpolation=cv.INTER_AREA)
        moved = cv.warpAffine(small,np.float32([[1,0,delta[0]/3],[0,1,delta[1]/3]]),
                              (w//3,h//3), borderMode=cv.BORDER_REFLECT_101)
        # Para puntuar el verde utilizamos la rejilla nativa, sin interpolación.
        shifts = []
        for j, gray in enumerate([small, moved]):
            if not i:
                trackers.append(Tracker(gray,center,axis))
            shifts.append(trackers[j].displacement(gray))
        a,b = shifts
        direct = sample(frame,center,axis)
        fixed = sample(frame,center-delta,axis)
        if a is None or b is None:
            error.append(np.nan)
            signals.append([direct, fixed, np.full(7,np.nan), np.full(7,np.nan)])
            continue
        error.append(np.linalg.norm((b-a)-delta))
        signals.append([direct, fixed, sample(frame,center+a,axis), sample(frame,center+b-delta,axis)])
    return dict(pts=np.array(stamps), signals=np.array(signals), pixelError=np.array(error))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("destino",type=Path,nargs="?")
    p.add_argument("--local", type=Path)
    p.add_argument("--textura", action="store_true")
    args=p.parse_args()
    if bool(args.local)==bool(args.destino):
        p.error("Elige salida de desarrollo o --local sin salida.")
    if args.local:
        from privado241 import locate
        from auditar262 import tracked
        d=measure(args.local,geo=locate(args.local),texture=args.textura)
        print(json.dumps(tracked({k:v[None] for k,v in d.items()}),indent=2))
        return
    from entradas156 import available
    from fuentes230 import MARKS, ORDINALS
    records=list(available())
    if len(records)!=70:
        raise ValueError("Cambió el catálogo de desarrollo.")
    rows=[]
    for ordinal,mark in zip(ORDINALS,MARKS,strict=True):
        path,src,_=records[ordinal]
        if src != ("finger" if ordinal >= 37 else "evidence2"):
            raise ValueError("Familia de fuente inesperada.")
        rows.append(measure(path,mark=mark,texture=args.textura))
        print(len(rows), flush=True)
    np.savez_compressed(args.destino,**{k:np.stack([r[k] for r in rows]) for k in rows[0]})


if __name__=="__main__":
    main()
