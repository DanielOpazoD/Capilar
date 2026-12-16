"""Banco de MP4 con dos o tres dedos. Generación y evaluación en procesos distintos."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from escena32 import Hand, F
from fisica import remaining

BANKS = {'desarrollo':(330001,80),'examen':(340001,160),'intruso':(350001,80),
         'curso':(360001,720),'transferencia':(370001,120)}
START = 2.5


def translation(t,hand,kind):
    t = np.maximum(0.,np.asarray(t))
    u = np.sin(1.65*t+hand.phase)
    v = np.cos(.95*t+hand.phase)
    w = hand.mag*(1.-np.exp(-2*t))*(.82+.18*np.cos(.9*t))
    if kind=='corte':
        # Durante un corte cambia la posición aparente de todos los dedos.
        u = u*w+hand.sign*13.*((t>1.45)&(t<2.95))
    else:
        u = u*w
    return np.stack([u,.65*v*w],axis=-1)


def video(dest,hand,seed,idx,kind,j,T,shape,crf,fps):
    key = sha256(f'32/{seed}/{idx}'.encode()).hexdigest()[:20]
    path = dest/'clips'/(key+'.mp4')
    cmd = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
           '-s','90x160','-r',str(fps),'-i','pipe:0','-an','-c:v','libx264',
           '-threads','1','-preset','veryfast','-crf',str(crf),'-pix_fmt','yuv420p',str(path)]
    tx = np.arange(-round(START*fps),15*fps)/fps
    delta = translation(tx,hand,kind)
    rem = remaining(tx,T,shape)*np.clip((tx+1.58)/.35,0.,1.)
    rem *= .91 if kind in ('senal','ajeno','corte') else 0.
    u = np.maximum(tx,0)
    motion = np.maximum((-1.68-tx)/.42,tx/hand.duration).clip(0,1)
    # El decaimiento especular no debe dar una pista del T90.
    tau = np.random.default_rng(914000+seed).uniform(.64,3.75)
    glint = hand.shine*np.exp(-u/tau)
    if kind=='plano':
        glint *= 0
    if kind=='reflejo':
        glint *= 2.
    if kind=='tardio':
        glint = .32*np.exp(-((u-1.35)/1.12)**2)
    other = next(a for a in hand.index if a!=j)
    signal_at = other if kind=='ajeno' else j
    operator_at = j
    # Ruido idéntico por fotograma entre las dos intervenciones de cada familia.
    hand.rng = np.random.default_rng(seed+760000)
    gain = 1.+.04*np.exp(-u/1.27)*np.sin(hand.phase)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(len(tx)):
            k = operator_at if motion[i]<1 else signal_at
            d = rem[i] if kind!='ajeno' or motion[i]>=1 else 0.
            frame = hand.render(k,d,motion[i],glint[i],F(gain[i]),delta[i],
                                other if kind=='vecino' else j)
            proc.stdin.write(frame.tobytes())
    if proc.returncode:
        raise RuntimeError(key)
    return dict(key=key,seed=seed,kind=kind,glove=hand.glove,n=hand.n,direction=hand.sign,
                target=j,fps=fps,T=float(T) if kind in ('senal','corte') else None,
                shape=shape,crf=crf,start=START,sha256=sha256(path.read_bytes()).hexdigest())


def generate(job):
    bank,dest,seed = job
    h = Hand(seed)
    rng = np.random.default_rng(810000+seed)
    fps = int(rng.choice([20,24,30]))
    crf = int(rng.integers(16,28))
    T = rng.uniform(.95,9.5)
    shape = float(rng.choice([.78,1.,1.35,1.7,0.]))
    a,b = h.index
    kinds = [('senal',a),('senal',b), (('plano','reflejo','tardio','vecino')[(seed//16+seed)%4],a)]
    if bank=='intruso':
        kinds = [('ajeno',a),('corte',b)]
    times = [T]*3
    if bank in ('curso','transferencia'):
        kinds[2] = ('senal',a)
        times[2] = (T-.95+4.275)%8.55+.95
    return [video(dest,h,seed,i,kind,j,times[i],shape,crf,fps) for i,(kind,j) in enumerate(kinds)]


def create(work,bank):
    first,n = BANKS[bank]
    dest = work/bank
    (dest/'clips').mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(10) as p, (dest/'truth.jsonl').open('x') as out:
        for i,rows in enumerate(p.map(generate,[(bank,dest,j) for j in range(first,first+n)]),1):
            for r in rows:
                print(json.dumps(r,allow_nan=False),file=out,flush=True)
            if i%10==0:
                print(bank,i,flush=True)


if __name__=='__main__':
    for name in sys.argv[2:]:
        create(Path(sys.argv[1]),name)
