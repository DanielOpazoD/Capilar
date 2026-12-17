"""Calibración suplementaria solo con controles. Cambia tanto el punto de detención como la velocidad."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import os,time,json
import numpy as np
import banco61,extraer61
from banco61 import ROOT,pool_init

SEEDS=range(1716001,1716321)
FOLDER=ROOT/'seguridad'
def negatives(name,seed):
    gen=np.random.default_rng([61508,seed])
    # No fijar la parada al mismo segundo ni al mismo porcentaje para todas las manos.
    yield 'detenido',None,float(gen.uniform(3.1,9.8)),float(gen.uniform(.101,.14))
    yield 'parcial',None,float(gen.uniform(1.4,7.2)),float(gen.uniform(.101,.16))

def work(seed):
    with patch.object(banco61,'ROOT',FOLDER),patch.object(extraer61,'ROOT',FOLDER),patch.object(banco61,'schedule',negatives):
        banco61.generate(('entrena',seed,sha256(Path(__file__).read_bytes()).hexdigest()))
        rows,seen=extraer61.read(('entrena',seed))
    assert len(rows)==2 and all(r['T'] is None for r in rows)
    return rows,seen

def main():
    (FOLDER/'entrena/clips').mkdir(parents=True,exist_ok=True)
    t=time.monotonic()
    items=[];records=[];ids=[]
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        for k,(rows,obs) in enumerate(pool.map(work,SEEDS),1):
            ids.extend(len(records)+j for j,_ in obs)
            records.extend(rows)
            items.extend(x for _,x in obs)
            if k%16==0:print(k,len(items),round(time.monotonic()-t,1),flush=True)
    assert len(set(r['sha'] for r in records))==640
    arrays={k:np.stack([v[k] for v in items]) for k in ('x','q','rest','support')}
    np.savez_compressed(ROOT/'seguridad0.npz',index=ids,**arrays)
    (ROOT/'seguridad0.json').write_text(json.dumps(records))

if __name__=='__main__':main()
