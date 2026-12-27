"""Prueba independiente sobre pares que se detienen o retoman en la misma mano."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import os,json,itertools,tempfile,time
import cv2 as cv
import numpy as np
from banco53 import BANK,ROOT,save
from candidato53 import run
from verificar53 import equivalent
from preparar51 import pool_init,files
from referencia36 import cut
from examen53 import EXAMS,sealed

def prefix(paths):
    captures = [cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1]) for p in paths]
    count = 0
    digest = sha256()
    try:
        while True:
            (ok,left),(ok2,right) = [v.read() for v in captures]
            if not (ok and ok2 and np.array_equal(left,right)):
                break
            digest.update(left.tobytes())
            count += 1
    finally:
        for v in captures:
            v.release()
    return count,digest.hexdigest()

def compare(job):
    name,seed,seal = job
    folder = BANK[name][0]
    rows = json.loads((folder/f'{seed}.json').read_text())
    data = []
    for a in rows:
        if a['variant']!='parcial' or a['smooth']:
            continue
        matches = [r for r in rows if r['spec']==a['spec'] and r['variant']=='reanuda']
        assert len(matches)==(3 if name=='limite' else 1)
        for b in matches:
            assert a['start']==b['start'] and a['fps']==b['fps'] and a['shift']==b['shift']
            paths = [files(folder,x)[0] for x in [a,b]]
            n,digest = prefix(paths)
            t = (n-1)/a['fps']
            q = dict(bank=name,seed=seed,stop=a['key'],resume=b['key'],count=n,until=t,digest=digest,
                     relative=t-a['start'],checked=False)
            if t>=7.:
                with tempfile.TemporaryDirectory() as tmp:
                    pair = [Path(tmp)/f'{i}.mp4' for i in range(2)]
                    for p,v in zip(paths,pair):
                        cut(p,v,n)
                    assert prefix(pair)==(n,digest)
                    (x,f),(y,g) = map(run,pair)
                    q.update(checked=True,equal=equivalent(x,y) and f==g,event=x,decision=f)
            data.append(q)
    assert all(p.get('equal',True) for p in data),seed
    save(ROOT/'pares'/f'{seed}.json',dict(seal=seal,pairs=data))

def main():
    tag = sealed()
    (ROOT/'pares').mkdir(exist_ok=True)
    tasks = [(name,seed,tag) for name in EXAMS for seed in BANK[name][1]]
    t = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(compare,tasks),1):
            if i%24==0:
                print(i,'manos',round(time.monotonic()-t,1),flush=True)
    assert sealed()==tag

if __name__=='__main__':
    main()
