"""Réplica independiente en 144 manos y cinco exposiciones por mano."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from hashlib import sha256
import os,time,subprocess
import torch
from base49 import HERE,ROOT,TEST,FIT,VALID,PILOT,save
from compresion49 import Tee,SCENES,Camera,design,job,decode,read,initial_frame,measure,save_track,sealed
from camara49 import CASES

HANDS = range(1506001,1506145)
PATHS = (ROOT/'replica-original',ROOT/'replica-detalle')

def work(seed):
    torch.set_num_threads(1)
    dest = PATHS[0]/f'{seed}.json'
    if dest.exists():
        return
    with patch.dict(CASES,sensor=(PATHS[0],HANDS)):
        items = list(design('sensor',seed))
    hand = Camera(items[0])
    pairs = []
    for v in items:
        if v['variant'] not in SCENES:
            continue
        original = PATHS[0]/'clips'/(v['key']+'.mp4')
        with patch.object(subprocess,'Popen',lambda cmd,**kw:Tee(cmd,original,None,**kw)):
            r = hand.render(v,PATHS[1]/'clips')
        pair = []
        for folder,crf in zip(PATHS,(v['crf'],12),strict=True):
            path = folder/'clips'/original.name
            t,im,raw = decode(path)
            assert abs(t[-1]-r['start']-10.)<1.e-5
            rest = initial_frame(path)
            save_track(folder/(v['key']+'.npz'),read(t,im,raw,rest))
            old = measure(t,im,raw,rest)[0]['47']
            row = dict(r,crf=crf,size=path.stat().st_size,sha256=sha256(path.read_bytes()).hexdigest(),
                       cuts={'10':{'47':old}})
            pair.append(job((folder,row)))
        pairs.append(pair)
    save(dest,pairs)

def check():
    sealed()
    other = FIT+VALID+(PILOT,)+sum(TEST.values(),())
    assert not set(HANDS)&{i for _,span in other for i in span}
    for row in (HERE/'replica.sha256').read_text().splitlines():
        h,name = row.split()
        assert sha256((HERE/name).read_bytes()).hexdigest()==h,name

if __name__=='__main__':
    check()
    for folder in PATHS:
        (folder/'clips').mkdir(exist_ok=True,parents=True)
        tag = folder/'sello'
        seal = (HERE/'replica.sha256').read_text()
        if not tag.exists():
            tag.write_text(seal)
        assert tag.read_text()==seal
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for i,_ in enumerate(pool.map(work,HANDS),1):
            if i%12==0:
                print(i,round(time.monotonic()-start,1),flush=True)
