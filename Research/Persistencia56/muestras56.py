"""Una oportunidad anterior ya aceptada, o una verificación al llegar a 9,8 s."""
from concurrent.futures import ProcessPoolExecutor
import json,os
import numpy as np
from banco56 import ROOT,old,files,pool_init,verify
from banco45 import load_track
from observar48 import checkpoint
from candidato55 import decide,EPS
from registro55 import sample
from reflejo56 import encode

PAST = ('piloto','ensayo','examen','transferencia','limite','desafio','ondas','replica')

def previous():
    return [r for k in PAST for r in json.loads((old.ROOT/f'resultados-{k}.json').read_text())['rows']]

def shot(z,e):
    if not z:
        return
    if e and abs(e['onset']-z['m']['onset'])>EPS:
        return
    at = e['at'] if e else checkpoint(z)
    v = sample(z,at)
    if v:
        return at,*v

def extract(job):
    path,e = job
    return shot(load_track(path),e)

def map_batch(rows,folder,pool):
    jobs = [(files(folder if folder else old.ROOT/r['bank'],r)[1],decide(r.get('primera',r['reader']))[0]) for r in rows]
    carry = []
    for i,obs in enumerate(pool.map(extract,jobs,chunksize=8)):
        if obs:
            carry.append((i,*obs))
    if not carry:
        return
    ids,ats,a,b = zip(*carry)
    yield np.array(ids),np.array(ats),encode(np.stack(a),np.stack(b))

def develop():
    verify()
    pool_init()
    rows = previous()
    for r in rows:
        assert 1560001<=r['seed']<1570001
        assert decide(r['reader'])[0]==r['predictions']['55']['value']
    out = []
    with ProcessPoolExecutor(int(os.getenv('NCPU','2')),initializer=pool_init) as pool:
        for j in range(0,len(rows),128):
            for ix,t,f in map_batch(rows[j:j+128],None,pool):
                out.append((ix+j,t,f))
    ids,at,x = [np.concatenate(v) for v in zip(*out)]
    np.savez(ROOT/'historico.npz',idx=ids,at=at,x=x,keys=[r['key'] for r in rows])
    print(len(rows),len(set(r['seed'] for r in rows)),len(ids),flush=True)

if __name__=='__main__':
    develop()
