"""Comprobación adicional de prefijos intermedios, una toma por mano, selección por posición fija."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from collections import Counter
import json,os,tempfile
from preparar51 import pool_init
from verificar51 import same,cut
from candidato51 import run
from examen51 import sealed
from banco51 import ROOT,HERE,BANK

def prefix(task):
    r,seconds = task
    frames = round((r['start']+seconds)*r['fps'])+1
    path = BANK['examen'][0]/'clips'/(r['key']+'.mp4')
    ref = r['predictions']['51']['value']
    before = ref if ref and ref['at']<=(frames-1)/r['fps']+1.e-7 else None
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)/'prefijo.mp4'
        cut(path,q,frames)
        got = run(q)
    return dict(key=r['key'],positive=r['T'] is not None,seconds=seconds,expected=bool(before),
                observed=bool(got),consistent=same(before,got))

if __name__=='__main__':
    sealed()
    rows = json.loads((ROOT/'resultados-examen.json').read_text())
    tasks = [(rows[12*i+i%12],(5.,7.5,9.5)[(i//12)%3]) for i in range(240)]
    assert len(set(r['seed'] for r,t in tasks))==240
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        data = list(pool.map(prefix,tasks))
    table = dict(agree=sum(a['consistent'] for a in data),n=len(data),
                 negative=sum(not a['positive'] for a in data),
                 early_reply=sum(a['expected'] for a in data),unexpected=[a for a in data if not a['consistent']])
    (HERE/'datos').mkdir(exist_ok=True)
    (HERE/'datos'/'prefijos.json').write_text(json.dumps(table,indent=1)+'\n')
    print(table)
