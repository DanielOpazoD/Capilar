"""Reserva complementaria exclusiva para clasificación de patrones. No entrena el cronómetro."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import os
import banco57 as b
from banco57 import pool_init,verify,ROOT,prior

FOLDER = ROOT/'gradiente'
NEW = {k:(FOLDER/k,range(a,a+48)) for k,a in [('luz',1587001),('doble',1588001)]}
DEV = {k:prior.BANK[k] for k in ('luz','ensayo')}

def generate(job):
    # Este ensayo no evalúa ningún tiempo, así que se omite la lectura 47 de las tomas.
    with patch.dict(b.BANK,NEW),patch.object(b,'measure',return_value=({'47':None},)):
        b.light(*job)

def main():
    verify()
    used = {h for _,ids in list(b.BANK.values())+list(prior.BANK.values()) for h in ids}
    fresh = [h for _,ids in NEW.values() for h in ids]
    assert not set(fresh)&used and len(set(fresh))==96 and min(fresh)>max(used)
    for folder,_ in NEW.values():
        (folder/'clips').mkdir(parents=True,exist_ok=True)
    jobs = [(k,h) for k,(_,ids) in NEW.items() for h in ids]
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(generate,jobs),1):
            if i%8==0:
                print('reserva',i,flush=True)

if __name__=='__main__':
    main()
