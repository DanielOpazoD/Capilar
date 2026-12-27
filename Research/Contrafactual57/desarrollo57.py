"""Diseño histórico. Los calibradores excluyen todas las tomas de cada mano predicha."""
import numpy as np
from banco57 import ROOT,HERE,save,pool_init
from observacion57 import prepared
from examen57 import ARMS,evaluate,overview
from candidato57 import decide
from examenB45 import isolated

def main():
    pool_init()
    result = {}
    with np.load(ROOT/'pliegues-todos.npz') as p:
        estimates = {k:(w.tolist(),float(y[2])) for k,w,y in zip(p['keys'],p['cal'],p['y'],strict=True)}
    for name in ('55','56'):
        rows = []
        for r in prepared(name):
            x = r.get('obs57')
            if x:
                x['cal'],x['base'] = estimates[r['key']]
            rows.append(evaluate(name,r))
        item = dict(total=overview(rows,ARMS),luz=overview([r for r in rows if r['spec']],ARMS))
        item['nuevos'] = sum(r['predictions']['57']['fp'] and not r['predictions']['56']['fp'] for r in rows)
        result[name] = item
        print(name,[(a,v['ok'],v['hits'],round(v['mae'],4),v['fp']) for a,v in item['total'].items()],item['nuevos'])
    (HERE/'datos').mkdir(exist_ok=True)
    save(HERE/'datos/Desarrollo.json',result)

if __name__=='__main__':
    main()
