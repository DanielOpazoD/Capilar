"""Puntuar la réplica sin volver a ajustar ningún parámetro."""
import json
import time
from banco44 import ROOT,save,IDS
from examen44 import evaluate,check,show,config
from replica44 import SETS
from comprobar44 import run
from espacial44 import identity,thin


def read():
    IDS.update(SETS)
    check()
    cfg = config()
    out = []
    for bank,total in zip(SETS,(540,600),strict=True):
        start = time.monotonic()
        while len(list((ROOT/bank/'reposo').glob('*.json')))<total:
            if time.monotonic()-start>1800:
                raise TimeoutError('Faltan videos de la réplica')
            time.sleep(3)
        assert cfg['weights']==json.loads((ROOT/bank/'ventanas/pesos.json').read_text())
        rows = list(evaluate(bank,cfg))
        assert len(rows)==total
        print(bank,flush=True)
        show(rows)
        out.extend(rows)
        save(ROOT/(bank+'.json'),rows)
    first = json.loads((ROOT/'cierres.json').read_text())
    assert len(set(r['seed'] for r in first+out))==720
    assert len(set(r['key'] for r in first+out))==2280
    save(ROOT/'replica.json',out)
    show(out)
    print('Ambos',flush=True)
    show(first+out)
    hits = [(r,r['predictions']['44']['value']) for r in out if r['predictions']['44']['value']]
    coords = [identity(r,e) for r,e in hits]
    save(ROOT/'identidad2.json',dict(issued=len(coords),neighbor=sum(v['neighbor'] for v in coords),
            correct=sum(v['correct'] for v in coords),distance=thin([v['distance'] for v in coords]),
            onset=thin([v['onset'] for v in coords])))
    run(ROOT/'replica.json',ROOT/'comprobacion2.json')


if __name__=='__main__':
    read()
