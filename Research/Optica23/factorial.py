"""Efectos emparejados de AE/balance, reflejo y codificación sobre los mismos bytes."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys
import numpy as np
from escena import Scene


def pair(args):
    folder, group, cfg = args
    scene = Scene(**cfg)
    fps = scene.fps
    rows = []
    procs = []
    for codec, options in [('rgb',['-c:v','libx264rgb','-crf','0','-pix_fmt','rgb24']),
                           ('420',['-c:v','libx264','-crf','20','-pix_fmt','yuv420p'])]:
        key = sha256(f'factor23.{group}.{cfg}.{codec}'.encode()).hexdigest()[:16]
        path = folder/(key+'.mp4')
        command = ['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
                   '-s','144x256','-r',str(fps),'-i','pipe:0','-an',*options,
                   '-threads','1','-preset','veryfast',str(path)]
        procs.append(subprocess.Popen(command,stdin=subprocess.PIPE))
        rows.append(dict(key=key,group=group,cfg=cfg,variant=codec))
    try:
        for i in range(fps*18):
            raw = scene.render(i/fps-3).tobytes()
            for proc in procs:
                proc.stdin.write(raw)
    finally:
        for proc in procs:
            proc.stdin.close()
        codes = [proc.wait() for proc in procs]
        if any(codes):
            raise RuntimeError(codes)
    for row in rows:
        path = folder/(row['key']+'.mp4')
        row['hash'] = sha256(path.read_bytes()).hexdigest()
    return rows


def tasks(folder):
    rng = np.random.default_rng(23707)
    for i in range(32):
        shared = dict(seed=int(rng.integers(2**31)), control=i>=24,
                      t90=(.9,1.8,3.,4.,5.5,7.5)[i%6],shape=(1.,.85,1.7,0.)[i//6%4],
                      yaw=float(rng.uniform(-28,28)),pigment=float(rng.uniform(.02,.18)),
                      glove=i%2==0, neighbor=(i//2)%2==0)
        for auto in (True,False):
            for flash in (True,False):
                yield folder, i, dict(shared,auto=auto,flash=flash)


if __name__=='__main__':
    root = Path(sys.argv[1])/'factorial'
    clips = root/'clips'
    clips.mkdir(parents=True,exist_ok=False)
    with ProcessPoolExecutor(6) as pool, (root/'truth.jsonl').open('x') as out:
        for rows in pool.map(pair,tasks(clips)):
            for row in rows:
                print(json.dumps(row),file=out,flush=True)
