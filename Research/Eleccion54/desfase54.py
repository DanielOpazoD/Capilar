"""¿El adelanto de un parche anticipa lo que después se ve en su vecino?"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from hashlib import sha256
import numpy as np
import os,json,time
import onda54
from banco54 import ROOT,HERE,BANK,verify
from replica54 import NEW,batch
from preparar51 import pool_init
from banco45 import load_track
from gradiente54 import map_at,X,Y
from scipy.ndimage import gaussian_filter1d

SECOND = range(1558001,1558097)
DIR2 = ROOT/'direccion'

def create(seed):
    with patch.multiple(onda54,HANDS=SECOND,DIR=DIR2):
        onda54.job(seed)

def render():
    with patch.dict(BANK,direccion=(DIR2,SECOND),onda=(onda54.DIR,onda54.HANDS),**{k:batch(k)[1:] for k in NEW}):
        verify()
    (DIR2/'clips').mkdir(exist_ok=True,parents=True)
    start = time.monotonic()
    h = sha256((HERE/'onda54.py').read_bytes()).hexdigest()
    stamp = DIR2/'sello'
    if not stamp.exists():
        stamp.write_text(h)
    assert stamp.read_text()==h
    with ProcessPoolExecutor(int(os.getenv('NCPU','10')),initializer=pool_init) as pool:
        for j,_ in enumerate(pool.map(create,SECOND),1):
            if j%12==0:
                print(j,round(time.monotonic()-start,1),flush=True)

if __name__=='__main__':
    render()
