"""Repetición exacta del dominio de Capilar 48 con manos y ruido nuevos."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from pathlib import Path
from hashlib import sha256
import time,os
import replica48
from base49 import SHORT,LIMIT,verify_groups
from examenC48 import sealed

def task(pair):
    with patch.multiple(replica48,REPLICA=SHORT,PAIRS=LIMIT):
        replica48.job(pair)

if __name__=='__main__':
    sealed()
    verify_groups()
    jobs = []
    for j,(folder,ids) in enumerate(SHORT+(LIMIT,)):
        (folder/'clips').mkdir(parents=True,exist_ok=True)
        tag = folder/'sello'
        source = sha256(Path(__file__).read_bytes()).hexdigest()
        if not tag.exists():
            tag.write_text(source)
        assert tag.read_text()==source
        jobs.extend((j,seed) for seed in ids)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for i,_ in enumerate(pool.map(task,jobs),1):
            if i%24==0:
                print(i,round(time.monotonic()-start,1),flush=True)
