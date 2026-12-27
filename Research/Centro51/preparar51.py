"""Conservar la primera decisión del comparador aunque no se consiga una malla."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json,sys,os,time
import torch
from banco45 import load_track
from base51 import baseline
from banco51 import ROOT,BANK,SENSOR,PILOT,STUDY,SIDE,PRESS,TEST,records,verify,save

def cases(name):
    if name=='desafio':
        # Estrés histórico para desarrollo, nunca examen independiente.
        from banco51 import SECOND,PATHS
        from contraste48 import CHALLENGE
        from suave48 import STRESS
        yield from records((CHALLENGE,STRESS))
        for s in SECOND:
            for pair in json.loads((PATHS[0]/f'{s}.json').read_text()):
                yield PATHS[0],pair[0]
    elif name=='anteriores':
        yield from records((SENSOR,PILOT,STUDY,(SIDE,PRESS))+TEST['limite']+TEST['corta'])
    else:
        folder,hands = BANK[name]
        for s in hands:
            t = time.monotonic()
            while not (folder/f'{s}.json').exists():
                if time.monotonic()-t>360.:
                    raise TimeoutError(s)
                time.sleep(2.)
            yield from records(((folder,[s]),))

def files(folder,r):
    return folder/'clips'/(r['key']+'.mp4'),folder/(r['key']+'.npz')

def prior(job):
    folder,r = job
    dest = ROOT/'previa'/(r['key']+'.json')
    if dest.exists():
        return
    path,meta = files(folder,r)
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    old = r['cuts']['10']['47']
    z = load_track(meta)
    e,h = baseline(path,z,old)
    save(dest,[e,h])

def pool_init():
    torch.set_num_threads(1)

def run(fun,names):
    verify()
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        for name in names:
            jobs = list(cases(name))
            print(name,len(jobs),flush=True)
            for i,_ in enumerate(pool.map(fun,jobs,chunksize=4),1):
                if i%200==0 or i==len(jobs):
                    print(name,i,round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    (ROOT/'previa').mkdir(parents=True,exist_ok=True)
    run(prior,sys.argv[1:])
