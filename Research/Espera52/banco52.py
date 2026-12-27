"""Particiones por mano y estrés con pausas de nivel y duración independientes."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import os,time,sys
import numpy as np
from scipy.optimize import brentq
import banco51 as old
from banco51 import save,records

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r52'
OUT = HERE.parents[2]/'outputs/Capilar-52'
BANK = {k:(ROOT/k,range(start,start+n)) for k,start,n in [
    ('piloto',1530001,64),('examen',1531001,192),('transferencia',1532001,96)]}

def verify():
    old.verify()
    used = set(old.SECOND)|set(old.PRESS)|set(old.STUDY[1])
    for _,ids in old.FIT+old.VALID+(old.PILOT,)+sum(old.TEST.values(),())+tuple(old.BANK.values()):
        used.update(ids)
    for folder,ids in BANK.values():
        assert not used.intersection(ids)
        used.update(ids)

def design(name,seed):
    base = list(original(name,seed))
    if name!='transferencia':
        yield from base
        return
    rng = np.random.default_rng([5233,seed])
    # Igual cámara y mismo contacto en la pareja pausa / detención.
    source = base[6+int(rng.random()<.5)]
    level = float(rng.uniform(.108,.26))
    duration = float(rng.uniform(1.3,7.35))
    delay = float(rng.uniform(.60,min(3.9,9.9-duration)))
    slow = float(rng.uniform(8.,9.87))
    a = dict(source,level=level,duration=duration,smooth=False,ramp=0.)
    stop = float(brentq(lambda sec:float(old.cam.baseline(sec,a))-level,0.,duration))
    for j,(label,group,goal,length) in enumerate([
          ('normal','normal',duration,duration),('reanuda','retoma',duration+delay,duration),
          ('parcial','parcial',None,duration),('lento','normal',slow,slow)]):
        r = dict(a,variant=label,group=group,duration=length,T=goal,stop=stop,split=stop,
            delay=delay,resume=stop+delay,key=sha256(f'52/{seed}/{j}'.encode()).hexdigest()[:24])
        assert abs(old.cam.profile(goal,r)-.10)<1.e-6 if goal else old.cam.profile(10.,r)>.10
        yield r

original = old.series
def simulate(task):
    with patch.dict(old.BANK,BANK),patch.object(old,'series',design):
        old.work(task)

def main(names):
    verify()
    jobs = []
    for name in names:
        folder,ids = BANK[name]
        (folder/'clips').mkdir(parents=True,exist_ok=True)
        file = folder/'sello'
        h = sha256(b''.join(Path(m).read_bytes() for m in [__file__,old.__file__,old.cam.__file__])).hexdigest()
        if not file.exists():
            file.write_text(h)
        assert file.read_text()==h
        jobs.extend((name,s) for s in ids)
    st = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for i,_ in enumerate(pool.map(simulate,jobs),1):
            if i%8==0 or i==len(jobs):
                print(i,jobs[i-1][0],round(time.monotonic()-st,1),flush=True)

if __name__=='__main__':
    main(sys.argv[1:] or list(BANK))
