"""Presión lateral, reflejo y desplazamiento independientes del reloj. Nunca se entrena con la prueba."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
from pathlib import Path
import json,os,sys,time
import cv2 as cv
import numpy as np
import torch
import camara49 as cam
from centro50 import geometry,HANDS as PRESS,FOLDER as SIDE
from banco50 import EXAM as STUDY,verify as previous
from replica49 import HANDS as SECOND,PATHS
from base49 import SENSOR,PILOT,TEST,FIT,VALID,save,records
from banco47 import decode,read,initial_frame,save_track
from analizar47 import measure

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r51'
OUT = HERE.parents[2]/'outputs/Capilar-51'
BANK = {k:(ROOT/k,range(start,start+n)) for k,start,n in [
    ('curso',1520001,96),('piloto',1521001,96),('examen',1522001,240)]}

def verify():
    previous()
    ids = set(SECOND)|set(PRESS)|set(STUDY[1])
    for _,span in FIT+VALID+(PILOT,)+sum(TEST.values(),()):
        ids.update(span)
    for _,span in BANK.values():
        assert not ids.intersection(span)
        ids.update(span)

def transport(r,t):
    """Transformación exacta en el plano de píxeles, reservada al generador y a la auditoría."""
    w = r['width']
    h = w*16//9
    delay = 1.-np.exp(-2.*t)
    angle = r['roll51']*delay*np.sin(.91*t+r['phase'])
    scale = 1.+r['zoom51']*delay*np.sin(1.23*t+r['phase2'])
    a = cv.getRotationMatrix2D(((w-1)/2,(h-1)/2),angle,scale)
    a[:,2] += cam.motion(np.array([t]),r)[0]*w/90
    return a

class CameraMotion:
    def __init__(self,r):
        self.r,self.n = r,0
    def __getattr__(self,k):
        return getattr(cv,k)
    def warpAffine(self,im,affine,size,**kwargs):
        self.n += 1
        return cv.warpAffine(im,transport(self.r,self.n/self.r['fps']).astype('f'),size,**kwargs)

def series(name,seed):
    with patch.dict(cam.CASES,sensor=BANK[name]):
        templates = {a['variant']:a for a in cam.design('sensor',seed)}
    rng = np.random.default_rng([5111,seed])
    distance = float(rng.uniform(2.2,3.9))
    move = bool(rng.random()<.4)
    config = dict(width=int(rng.choice([108,144,180],p=[.30,.50,.20])),
        crf=int(rng.choice([14,18,22,26])),auto=bool(rng.random()<.75),
        roll51=float(rng.uniform(2.5,7.5) if move else 0.),
        zoom51=float(rng.uniform(.015,.055) if move else 0.))
    offsets = (-distance,0.,distance)
    side = float(rng.choice(offsets))
    v = [('normal',x,lit) for x in offsets for lit in (False,True)]
    v += [(k,side,lit) for k in ('reanuda','parcial') for lit in (False,True)]
    v += [('nulo',side,True),('activo',side,bool(rng.integers(2)))]
    for j,(mode,x,lit) in enumerate(v):
        a = templates['ambos' if mode=='normal' else mode]
        key = sha256(f'51/{seed}/{j}'.encode()).hexdigest()[:24]
        q = dict(a,**config,shift=x,spec=lit,sweep=a['sweep'] if lit else 0.,
                 variant=mode,key=key,rotation=move)
        if q['T']:
            assert abs(cam.profile(q['T'],q)-.1)<1.e-6 and q['T']<10.
        elif mode!='nulo':
            assert cam.profile(10.,q)>.10
        yield q

def work(task):
    torch.set_num_threads(1)
    name,seed = task
    folder = BANK[name][0]
    dest = folder/f'{seed}.json'
    if dest.exists():
        return
    rows = []
    hands = {}
    for q in series(name,seed):
        shift = q['shift']
        if shift not in hands:
            hands[shift] = geometry(q,shift)
        hand,field,spot,axis = hands[shift]
        proxy = CameraMotion(q)
        with patch.object(cam,'cv',proxy):
            r = hand.render(dict(q,spot_xy=spot.tolist(),axis_xy=axis.tolist()),folder/'clips')
        assert proxy.n==10*q['fps']
        path = folder/'clips'/(q['key']+'.mp4')
        t,im,raw = decode(path)
        assert abs(t[-1]-q['start']-10.)<1.e-5
        rest = initial_frame(path)
        z = read(t,im,raw,rest)
        save_track(folder/(q['key']+'.npz'),z)
        old = measure(t,im,raw,rest)[0]['47']
        rows.append(dict(r,cuts={'10':{'47':old}}))
    save(dest,rows)

def produce(names):
    verify()
    jobs = []
    for name in names:
        folder,ids = BANK[name]
        (folder/'clips').mkdir(parents=True,exist_ok=True)
        tag = folder/'sello'
        code = sha256(Path(__file__).read_bytes()+Path(cam.__file__).read_bytes()).hexdigest()
        if not tag.exists():
            tag.write_text(code)
        assert tag.read_text()==code
        jobs.extend((name,i) for i in ids)
    t = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for i,_ in enumerate(pool.map(work,jobs),1):
            if i%8==0 or i==len(jobs):
                print(i,jobs[i-1][0],round(time.monotonic()-t,1),flush=True)

if __name__=='__main__':
    produce(sys.argv[1:] or list(BANK))
