"""Auditoría adicional tras el examen, separada de los criterios de elección."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from collections import Counter
import json,os,tempfile
import numpy as np
from preparar51 import pool_init
from verificar52 import equivalent,cut
from candidato52 import run
from examen52 import sealed,EXAMS,results
from banco52 import ROOT,HERE,BANK,save

def prefix(task):
    name,r,seconds,group = task
    frames = int(np.floor((r['start']+seconds)*r['fps']+1.e-7))+1
    path = BANK[name][0]/'clips'/(r['key']+'.mp4')
    ref = r['predictions']['52']['value']
    before = ref if ref and ref['at']<=(frames-1)/r['fps']+1.e-7 else None
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)/'prefijo.mp4'
        cut(path,q,frames)
        got,d = run(q)
    return dict(key=r['key'],positive=r['T'] is not None,seconds=seconds,expected=bool(before),
            observed=bool(got),consistent=equivalent(before,got),wait=bool(d['wait']),group=group)

def main():
    tag = sealed()
    tasks = []
    for name,size in zip(EXAMS,[12,4]):
        rows = results(name,tag)
        tasks += [(name,rows[size*i+i%size],(5.,7.5,9.5)[(i//size)%3],'rotación') for i in range(len(BANK[name][1]))]
        tasks += [(name,r,r['T']+4.9,'espera recortada') for r in rows
                   if r['diag']['wait'] and r['T'] and r['T']+4.9<10.]
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        data = list(pool.map(prefix,tasks))
    assert sealed()==tag
    save(ROOT/'intermedios.json',data)
    out = {}
    for g in ['rotación','espera recortada']:
        part = [r for r in data if r['group']==g]
        out[g] = dict(n=len(part),agree=sum(r['consistent'] for r in part),negatives=sum(not r['positive'] for r in part),
           emitted=sum(r['observed'] for r in part),wait=sum(r['wait'] for r in part),
           unexpected=[r for r in part if not r['consistent']])
    (HERE/'datos'/'prefijos.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
    print(out)

if __name__=='__main__':
    main()
