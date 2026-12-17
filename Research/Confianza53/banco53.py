"""Manos nuevas por banco. El renderizado y la adquisición son los de 52."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
import os,sys,time
import numpy as np
from desafio53 import challenge
from banco52 import old,design as original,verify as earlier,BANK as LAST,save,records

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r53'
OUT = HERE.parents[2]/'outputs/Capilar-53'
BANK = {k:(ROOT/k,range(start,start+n)) for k,start,n in [
    ('piloto',1540001,64),('examen',1541001,240),('transferencia',1542001,120),('limite',1543001,64),('desafio',1544001,480)]}
EXAMS = ('examen','transferencia','limite')

def verify():
    earlier()
    used = set(old.SECOND)|set(old.PRESS)|set(old.STUDY[1])
    for _,ids in old.FIT+old.VALID+(old.PILOT,)+sum(old.TEST.values(),())+tuple(old.BANK.values())+tuple(LAST.values()):
        used.update(ids)
    for _,ids in BANK.values():
        assert not used.intersection(ids)
        used.update(ids)

def design(name,seed):
    if name=='desafio':
        with patch.dict(old.BANK,transferencia=BANK[name]):
            a = list(original('transferencia',seed))[1]
        yield from challenge(seed,a,old.cam)
        return
    if name!='limite':
        yield from original(name,seed)
        return
    # Plazo de reanudación independiente del T90. La reanudación a 10,1 s
    # no aporta ningún cuadro. Se conservan los videos idénticos para auditar el lector.
    with patch.dict(old.BANK,transferencia=BANK['limite']):
        a = list(original('transferencia',seed))[1]
    for j,t in enumerate([9.5,9.9,10.1,None]):
        delay = (t or 11.)-a['stop']
        goal = a['duration']+delay
        q = dict(a,variant='reanuda' if t else 'parcial',group='retoma' if t else 'parcial',
              T=goal if goal<=10. and t else None,delay=delay,resume=t or 11.,
              key=sha256(f'53/{seed}/{j}'.encode()).hexdigest()[:24])
        assert delay>0 and (abs(old.cam.profile(goal,q)-.1)<1.e-6 if q['T'] else old.cam.profile(10.,q)>.1)
        yield q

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
        h = sha256(b''.join(Path(m).read_bytes() for m in [__file__,challenge.__code__.co_filename,original.__code__.co_filename,old.__file__,old.cam.__file__])).hexdigest()
        if not file.exists():
            file.write_text(h)
        assert file.read_text()==h
        jobs.extend((name,s) for s in ids)
    st = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','11'))) as pool:
        for i,_ in enumerate(pool.map(simulate,jobs),1):
            if i%8==0 or i==len(jobs):
                print(i,jobs[i-1][0],round(time.monotonic()-st,1),flush=True)

if __name__=='__main__':
    main(sys.argv[1:] or list(BANK))
