"""Preparar réplicas posteriores en un proceso aparte. No cambiar los paneles sellados."""
from concurrent.futures import ProcessPoolExecutor

import camara558 as cam
import optica559
import densidad561
from paneles558 import BANK,seeds

R=dict(rA=(31112001,48),rB=(31113001,48))
BANK.update(R)
for name in R:
    s=list(seeds(name))
    assert not set(s)&set(sum(densidad561.ALL.values(),[]))
    cam.GROUPS[name]=s
    densidad561.ALL[name]=s

def process(s):
    cam.run(s)
    optica559.make(s)
    densidad561.measure(s)
    return s

if __name__=='__main__':
    with ProcessPoolExecutor(4,initializer=cam.start) as pool:
        for name in R:
            for s in pool.map(process,seeds(name)): print(name,s,flush=True)
