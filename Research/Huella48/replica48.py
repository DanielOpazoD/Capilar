"""Confirmación en 600 parejas independientes y en una nueva serie corta completa."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from pathlib import Path
from hashlib import sha256
import time,os,sys
import contraste48 as challenge
import banco48 as bank
from banco48 import ROOT
from examen48 import sealed
from examen47 import check

REPLICA = ((ROOT/'replica-factor',range(1488001,1488097)),(ROOT/'replica-pausa',range(1489001,1489145)))
PAIRS = (ROOT/'replica-89',range(1490001,1490601))
original = challenge.design

def design(name,seed):
    a,b,c = list(original(name,seed))
    # Alternar el ritmo de forma independiente del tipo de detención.
    yield a if seed%4<2 else b
    yield c

def job(pair):
    j,seed = pair
    if j==2:
        with patch.multiple(challenge,CHALLENGE=PAIRS,design=design):
            challenge.job(seed)
    else:
        with patch.object(bank,'EXAM',REPLICA):
            bank.job(pair)

if __name__=='__main__':
    check()
    sealed()
    jobs = []
    for j,(folder,ids) in enumerate(REPLICA+(PAIRS,)):
        (folder/'clips').mkdir(parents=True,exist_ok=True)
        tag = folder/'sello'
        source = sha256(Path(__file__).read_bytes()).hexdigest()
        if not tag.exists():
            tag.write_text(source)
        assert tag.read_text()==source
        jobs.extend((j,seed) for seed in ids)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for i,_ in enumerate(pool.map(job,jobs),1):
            if i%24==0 or i==len(jobs):
                print(i,round(time.monotonic()-start,1),flush=True)
