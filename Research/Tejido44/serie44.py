"""Tercera serie breve para una comparación independiente de las rutas rápidas."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import time
import replica44
from banco44 import IDS,ROOT,save
from ventanas44 import hashes

BANK = 'breves3'
HANDS = range(1447001,1447181)
replica44.SETS[BANK] = HANDS
IDS[BANK] = HANDS


if __name__=='__main__':
    for k in ('lectores','ventanas','reposo','manos','clips'):
        (ROOT/BANK/k).mkdir(exist_ok=True,parents=True)
    f = ROOT/BANK/'ventanas'/'pesos.json'
    if not f.exists():
        save(f,hashes())
    assert hashes()==json.loads(f.read_text())
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','6'))) as pool:
        for i,_ in enumerate(pool.map(replica44.prepare,((BANK,s) for s in HANDS)),1):
            if i%20==0:
                print(i,len(HANDS),round(time.monotonic()-start,1),flush=True)
