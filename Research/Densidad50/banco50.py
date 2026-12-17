"""Muestreos emparejados por video y tres bloques de resolución nativa."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import time,os
import camara49 as cam
from base49 import FIT,VALID,TEST,PILOT
from replica49 import HANDS,check

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r50'
OUT = HERE.parents[2]/'outputs/Capilar-50'
EXAM = (ROOT/'examen',range(1510001,1510145))
original = cam.design

def cases(name,seed):
    size = (108,144,216)[(seed-EXAM[1].start)//48]
    for v in original(name,seed):
        yield dict(v,width=size,key=sha256(f"50/{seed}/{v['variant']}".encode()).hexdigest()[:24])

def worker(seed):
    with patch.dict(cam.CASES,sensor=EXAM),patch.object(cam,'design',cases):
        cam.work(('sensor',seed))

def verify():
    check()
    used = {j for _,s in FIT+VALID+sum(TEST.values(),())+(PILOT,) for j in s}
    assert not set(EXAM[1])&(used|set(HANDS))
    folder = EXAM[0]
    (folder/'clips').mkdir(parents=True,exist_ok=True)
    h = sha256(Path(__file__).read_bytes()+Path(cam.__file__).read_bytes()).hexdigest()
    tag = folder/'sello'
    if not tag.exists():
        tag.write_text(h)
    assert tag.read_text()==h

if __name__=='__main__':
    verify()
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for i,_ in enumerate(pool.map(worker,EXAM[1]),1):
            if i%8==0:
                print(i,round(time.monotonic()-start,1),flush=True)
