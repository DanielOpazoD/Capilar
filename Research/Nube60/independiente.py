"""Simular en el Mac y conservar únicamente lo observado en la visita de Capilar 60."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import json
import os
import time
import numpy as np
import cruce
import candidato60 as reader
from arbol60 import evidence
from banco60 import pool_init, ROOT
from contraste60 import curves
from distribucion60 import prepare
from elegido60 import SELECTED, tag

SEEDS = range(1697001, 1697081)
OUT = ROOT / 'cloud' / 'independiente'


def example(task):
    captured = {}
    infer, decide = reader.infer, reader.decide

    def remember(obs, w, clocks, f, g, active):
        if active:
            seq, _ = curves(**{k: obs[k][None] for k in ('t','rgb','local','shift','q')},
                            origin=np.asarray(w['origin'])[None], active=True)
            captured.update(a=prepare(seq, clocks)[0], f=evidence(clocks, f)[0],
                            base=float(clocks[0,0]), at=float(w['at']), onset=float(w['onset']))
        return infer(obs, w, clocks, f, g, active)

    def select(*args):
        e, d = decide(*args)
        if args[-1] == SELECTED:
            if e and e.get('via60'):
                assert abs(captured['at'] - e['at']) < 1e-7
                assert abs(captured['onset'] - e['onset']) < 1e-7
                captured['limit'] = min(10., e['at'] - e['onset'])
            else:
                captured.clear()
        return e, d

    with patch.object(reader, 'infer', remember), patch.object(cruce, 'decide', select), \
         patch.object(cruce, 'SEEDS', SEEDS), patch.object(cruce, 'WORK', OUT):
        r = cruce.experiment(task)
    return r, captured


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    stamp = tag()
    tasks = [(s,k,t) for s in SEEDS for k in ('simple','doble','nulo','parcial')
             for t in (range(1,10) if k in ('simple','doble') else [None])]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10')), initializer=pool_init) as pool:
        pairs = []
        for i, x in enumerate(pool.map(example, tasks)):
            pairs.append(x)
            if (i+1) % 100 == 0:
                print(i+1,round(time.monotonic()-start,1),flush=True)
    assert len({x['sha'] for x,_ in pairs}) == len(tasks) == 1600 and tag() == stamp
    take = [i for i,(_,x) in enumerate(pairs) if x]
    np.savez_compressed(OUT/'lecturas.npz', index=take,
                        **{k:np.stack([pairs[i][1][k] for i in take]) for k in ('a','f','base','limit')})
    (OUT/'registro.json').write_text(json.dumps(dict(rows=[x[0] for x in pairs],seal=stamp)))


if __name__ == '__main__':
    main()
