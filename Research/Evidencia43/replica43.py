"""Réplica independiente después del primer examen. No comparte personas ni clips con él."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import time
from unittest.mock import patch
import numpy as np
import torch
import banco43
from banco43 import ROOT,save
from entradas43 import add
from mapas43 import map_grid
from incremento43 import increments

IDS = range(1433001,1433181)
DEST = ROOT/'replica43'


def sample():
    # Elegir uno de j y j+90 para preservar cuotas de pausas, niveles y controles.
    rng = np.random.default_rng(431105)
    chosen = set(np.arange(90)+90*rng.integers(2,size=90))
    order = np.random.default_rng(IDS.start+43).permutation(len(IDS))
    return [seed for seed,j in zip(IDS,order) if j in chosen]


def job(seed):
    torch.set_num_threads(1)
    with patch.object(banco43,'ROOT',DEST),patch.dict(banco43.BANKS,examen=IDS):
        banco43.job(('examen',seed))
    base = DEST/'examen'
    for r in json.loads((base/'manos'/f'{seed}.json').read_text()):
        key = r['key']
        path = base/'entrada'/(key+'.json')
        if path.exists():
            continue
        with np.load(base/'mallas'/(key+'.npz'),allow_pickle=False) as a:
            seq = json.loads(str(a['seq']))
            grids = a['x']
        it = iter(zip(grids,map_grid(seq,grids),increments(grids),strict=True))
        for x in seq:
            if not x['m']['reason']:
                g,levels,d = next(it)
                add(x,g,levels)
                x['inc'] = [] if d is None else d.tolist()
        assert next(it,None) is None
        save(path,seq)


def load():
    root = DEST/'examen'
    for seed in sample():
        for r in json.loads((root/'manos'/f'{seed}.json').read_text()):
            seq = json.loads((root/'entrada'/(r['key']+'.json')).read_text())
            for x in seq:
                if 'inc' in x:
                    x['inc'] = np.array(x['inc'],dtype='f').reshape(-1,4)
            yield r,seq


if __name__=='__main__':
    for tag in ('clips','manos','mallas','entrada'):
        (DEST/'examen'/tag).mkdir(exist_ok=True,parents=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for i,_ in enumerate(pool.map(job,sample()),1):
            if i%5==0:
                print(i,90,round(time.monotonic()-start,1),flush=True)
