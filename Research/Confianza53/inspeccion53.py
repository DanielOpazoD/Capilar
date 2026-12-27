"""Conservar la primera evaluación, incluidos los casos donde la comprobación la refutó."""
import os,time,sys
from concurrent.futures import ProcessPoolExecutor
from preparar51 import pool_init
import examen53
from banco53 import ROOT,save,BANK,EXAMS
from verificar53 import check

def audit(job):
    try:
        return check(job)
    except AssertionError as exc:
        key = job[1]['key']
        save(ROOT/'incidencias'/(key+'.json'),dict(error=str(exc)))
        return dict(closed=False,postponed=False,waits=0,incident=key)

def inspect(task):
    examen53.check = audit
    examen53.examine(task)

if __name__=='__main__':
    seal = examen53.sealed()
    (ROOT/'evaluadas').mkdir(exist_ok=True)
    (ROOT/'incidencias').mkdir(exist_ok=True)
    tasks = [(name,s,seal) for name in (sys.argv[1:] or EXAMS) for s in BANK[name][1] if not examen53.path(s).exists()]
    with ProcessPoolExecutor(int(os.getenv('NCPU','7')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(inspect,tasks),1):
            if i%12==0:
                print(i,len(tasks),flush=True)
    assert seal==examen53.sealed()
