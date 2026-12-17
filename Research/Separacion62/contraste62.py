"""Segundo estudio independiente tras la primera réplica. No se reutiliza ningún identificador de mano."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from unittest.mock import patch
from pathlib import Path
import os
import banco62 as bank
from banco62 import make,pool_init,ROOT

FRESH={'nuevo':('examen',1821001,48),'dificil':('estres',1822001,32),'camara':('replica',1823001,48)}
original=bank.setup
def adapted(name,seed):
    return original(FRESH[name][0],seed)
def run(job):
    name,seed,h=job
    schedule=bank.schedule
    with patch.object(bank,'setup',adapted),patch.object(bank,'schedule',lambda k,s:schedule(FRESH[k][0],s)):
        make(job)

if __name__=='__main__':
    h=sha256(Path(__file__).read_bytes()+Path(bank.__file__).read_bytes()+(bank.HERE/'candado.sha256').read_bytes()).hexdigest()
    bank.SETS.update({k:(a,n) for k,(_,a,n) in FRESH.items()})
    jobs=[]
    for name,(_,a,n) in FRESH.items():
        (ROOT/name/'clips').mkdir(exist_ok=True,parents=True)
        jobs.extend((name,s,h) for s in range(a,a+n))
    with ProcessPoolExecutor(int(os.getenv('NCPU','15')),initializer=pool_init) as p:
        for i,_ in enumerate(p.map(run,jobs),1):
            if i%8==0:print('manos',i,flush=True)
    for name in FRESH:bank.pack(name)
