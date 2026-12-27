"""Lecturas históricas de 57. Reemplazo de los calibradores por predicciones fuera del pliegue."""
from collections import Counter
import json,sys
import numpy as np
from banco58 import ROOT,pool_init,save,old
from observacion57 import prepared
from candidato57 import decide as decide57
from orden57 import adjusted,sealed
from examenB45 import isolated

def gather(k):
    if k=='57':
        stamp = sealed()
        return [r for key in old.BANK for r in adjusted(key,'piloto' if key not in old.EXAMS else stamp)]
    assert k in ('55','56')
    rows = prepared(k)
    with np.load(old.ROOT/'pliegues-todos.npz') as a:
        oof = {key:(p.tolist(),float(y[2])) for key,p,y in zip(a['keys'],a['cal'],a['y'],strict=True)}
    for r in rows:
        x = r.get('obs57')
        if x:
            x['cal'],x['base'] = oof[r['key']]
        e,d = decide57(r['reader'],r.get('obs56'),x)
        r['diag'] = d
        r['predictions']['57'] = isolated(e,r)
    return rows

def history(k):
    return json.loads((ROOT/f'pasado-{k}.json').read_text())

if __name__=='__main__':
    pool_init()
    for k in sys.argv[1:] or ['55','56','57']:
        rows = gather(k)
        assert max(r['seed'] for r in rows)<1590001
        save(ROOT/f'pasado-{k}.json',rows)
        for start in [True,False]:
            part = [r for r in rows if bool(r['T'])==start and r.get('obs57') and not r['predictions']['57']['value']]
            print(k,start,len(part),Counter(r['reader']['reason'] for r in part),Counter(r['reader']['h'].get('motivo') for r in part),flush=True)
