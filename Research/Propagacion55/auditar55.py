"""Repetir el brazo temporal ampliado sin cambiar el lector principal."""
import os,json,time
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from unittest.mock import patch
from hashlib import sha256
from pathlib import Path
import verificar55
from examen55 import sealed,results,isolated,BANK,ROOT,pool_init,files,EXAMS,save
from candidato55 import first,decide,TIME,run
from replica55 import FOLDER,IDS,stamp
from resumen55 import dump,overview

TMP = ROOT/'auditoria-temporal'
def replay(job):
    name,r,seal = job
    path = files(BANK[name][0],r)[0]
    m = first(path,r['reader'],TIME)
    e,d = decide(m,True,TIME)
    prediction = isolated(e,r)
    orig = r['predictions']['54']
    with patch.multiple(verificar55,ROOT=TMP,decide=partial(decide,models=TIME),run=partial(run,models=TIME)):
        q = verificar55.check((name,dict(r,reader=m,predictions={'55':prediction},diag=d),seal))
    assert q['closed']==bool(e)
    return q,dict(sin=prediction),int(prediction['fp'] and not orig['fp'])

def boot():
    pool_init()
    BANK['replica'] = (FOLDER,IDS)

def main():
    h = sealed()
    g = stamp()
    seal = sha256(h.encode()+g.encode()+Path(__file__).read_bytes()).hexdigest()
    (TMP/'pruebas').mkdir(exist_ok=True,parents=True)
    start = time.monotonic()
    out = {}
    with ProcessPoolExecutor(int(os.getenv('NCPU','13')),initializer=boot) as pool:
        for name in (*EXAMS,'replica'):
            rows = results(name,g if name=='replica' else h)
            tasks = [(name,r,seal) for r in rows]
            checks = []
            for j,(q,p,fp) in enumerate(pool.map(replay,tasks),1):
                checks.append((q,p,fp))
                if j%480==0 or j==len(rows):
                    print(name,j,round(time.monotonic()-start,1),flush=True)
            tried = [dict(r,predictions=p) for r,(_,p,_) in zip(rows,checks,strict=True)]
            stats = overview(tried,('sin',))['sin']
            counts = {k:sum(int(u[0].get(k,0)) for u in checks) for k in ['closed','waits','separate','repeat']}
            out[name] = dict(resumen=stats,comprobado=counts,nuevos=sum(v[2] for v in checks))
    assert sealed()==h and stamp()==g
    dump('AuditoriaTemporal.json',out)

if __name__=='__main__':
    main()
