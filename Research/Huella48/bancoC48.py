"""Último examen independiente. Mismas familias de captura, nuevas manos y ruido."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from pathlib import Path
from hashlib import sha256
import time,os
import replica48
from banco48 import ROOT
from examenB48 import check

FINAL = ((ROOT/'final-factor',range(1491001,1491097)),(ROOT/'final-pausa',range(1492001,1492145)))
LIMIT = (ROOT/'final-89',range(1493001,1493601))

def task(pair):
    with patch.multiple(replica48,REPLICA=FINAL,PAIRS=LIMIT):
        replica48.job(pair)

if __name__=='__main__':
    check()
    jobs = []
    for j,(folder,ids) in enumerate(FINAL+(LIMIT,)):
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
