"""Segunda mitad disjunta de las manos de réplica. Una última prueba sin retocar las redes."""
from concurrent.futures import ProcessPoolExecutor
import os
import time
from unittest.mock import patch
import replica43 as replica

DEST = replica.ROOT/'confirmacion43'


def sample():
    return sorted(set(replica.IDS)-set(replica.sample()))


def load():
    ids = sample()
    with patch.object(replica,'DEST',DEST),patch.object(replica,'sample',lambda:ids):
        yield from replica.load()


def job(seed):
    with patch.object(replica,'DEST',DEST):
        replica.job(seed)


if __name__=='__main__':
    for tag in ('clips','manos','mallas','entrada'):
        (DEST/'examen'/tag).mkdir(exist_ok=True,parents=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for i,_ in enumerate(pool.map(job,sample()),1):
            if i%5==0:
                print(i,90,round(time.monotonic()-start,1),flush=True)
