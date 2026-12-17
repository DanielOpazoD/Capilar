"""Síntesis descriptiva de los dos estudios cortos para 46 y 47 ya congelados."""
from pathlib import Path
import json
from banco47 import ROOT,save
from practica47 import read_rows,evaluate
from replica_corta47 import SETS

if __name__=='__main__':
    v = read_rows()
    for folder,ids in SETS:
        for seed in ids:
            name = 'mapa2' if folder.name=='factor2' else 'plazo2'
            v.extend(dict(r,series=name) for r in json.loads((folder/f'{seed}.json').read_text()))
    assert len(v)==len({r['sha256'] for r in v})==1920
    assert len({r['seed'] for r in v})==480
    result = {}
    for t in (8,10):
        q = evaluate(v,t)
        # La intervención por pares de practica47 se limita al primer conjunto.
        del q['reflejo_aislado']
        result[str(t)] = q
        print(t,q['todos']['delta'])
    save(ROOT/'conjunto_corto.json',result)
