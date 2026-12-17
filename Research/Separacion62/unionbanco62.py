"""Tercer banco para la hipótesis de combinar los lectores. Semillas ajenas a los dos estudios previos."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import os
import contraste62 as experiment
from banco62 import ROOT,pool_init,pack,SETS
MIX={'comun':('examen',1831001,40),'exigente':('estres',1832001,16),'variacion':('replica',1833001,40)}
def run(job):
    experiment.FRESH=MIX
    return experiment.run(job)
if __name__=='__main__':
    h=sha256(Path(__file__).read_bytes()+Path(experiment.__file__).read_bytes()).hexdigest()
    jobs=[]
    for label,(_,seed,n) in MIX.items():
        (ROOT/label/'clips').mkdir(exist_ok=True,parents=True)
        SETS[label]=(seed,n)
        jobs.extend((label,i,h) for i in range(seed,seed+n))
    with ProcessPoolExecutor(int(os.getenv('NCPU','15')),initializer=pool_init) as p:
        for j,_ in enumerate(p.map(run,jobs),1):
            if j%8==0:print('manos',j,flush=True)
    for k in MIX:pack(k)
