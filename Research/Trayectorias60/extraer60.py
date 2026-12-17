"""Crear la caché de pares por video. Las etiquetas no entran en register."""
import os,time
import cv2 as cv
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from banco60 import ROOT,pool_init
from historia60 import location
from banco45 import load_track

from zonas60 import register

def decode_at(path,stamps):
    cap = cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    t,frames = [],[]
    try:
        while len(t)<len(stamps) and cap.grab():
            sec = cap.get(cv.CAP_PROP_POS_MSEC)/1000.
            if sec<stamps[len(t)]-1.e-5:
                continue
            ok,im = cap.retrieve()
            if not ok or abs(sec-stamps[len(t)])>.0001:
                raise ValueError('No se pudo reproducir el instante')
            if im.shape[1]>im.shape[0]:
                im = cv.rotate(im,cv.ROTATE_90_CLOCKWISE)
            frames.append(cv.resize(im.astype('f'),(90,160),interpolation=cv.INTER_AREA))
            t.append(sec)
    finally:
        cap.release()
    assert len(t)==len(stamps)
    return np.asarray(t),np.stack(frames)

def job(item):
    slot,seed,bank,key,at,onset = item
    path,p = location(dict(seed=int(seed),bank=bank,key=key))
    z = load_track(p)
    assert abs(z['m']['onset']-onset)<1.e-6
    stamps = z['at'][(z['at']-onset>=.42)&(z['at']<=at+1.e-7)&(z['support']>=.4)&(z['spread']<1.25)]
    t,raw = decode_at(path,stamps)
    x = register(t,raw,z,at)
    return x

def main():
    pool_init()
    with np.load(ROOT/'anterior.npz') as data:
        tasks = [(i,r[0],k,q,*r[-2:]) for i,(k,q,r) in enumerate(zip(data['bank'],data['key'],data['y']))]
    n = 180
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        for i in reversed(range(0,len(tasks),n)):
            dest = ROOT/f'material-{i}.npz'
            if dest.exists():
                continue
            subset = tasks[i:i+n]
            obs = list(pool.map(job,subset,chunksize=3))
            np.savez(dest,key=[r[3] for r in subset],**{k:np.stack([r[k] for r in obs]) for k in obs[0]})
            print(i,len(obs),round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    main()
