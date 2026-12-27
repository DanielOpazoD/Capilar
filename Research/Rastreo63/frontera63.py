"""Prueba independiente conservadora. Sin aplicar exclusiones previas se cuentan todas las propuestas."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import os
import banco63 as banco

HANDS=range(1908001,1908201)

def make(seed):
    # La misma ley de controles con semillas nuevas en una carpeta independiente.
    base=banco.ROOT
    banco.ROOT=base/'control'
    try:
        return banco.work(('limites',seed,sha256(Path(__file__).read_bytes()).hexdigest()))
    finally:banco.ROOT=base

if __name__=='__main__':
    base=banco.ROOT
    (base/'control/limites/clips').mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=banco.pool_init) as pool:
        for i,_ in enumerate(pool.map(make,HANDS)):
            if i%20==19:print(i+1,flush=True)
    banco.ROOT=base/'control'
    banco.SETS['limites']=(HANDS.start,len(HANDS))
    banco.pack('limites')
    for ext in ['json','npz']:
        (banco.ROOT/f'limites.{ext}').replace(base/f'frontera.{ext}')
