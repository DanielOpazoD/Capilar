"""Comprobar cada cifra histórica de 40C sin reutilizar las observaciones en caché."""
from concurrent.futures import ProcessPoolExecutor
import os
import json
import time
from comprobar40 import replay
from analizarC40 import inspect
from contraste40 import OLD,ROOT
from observar39 import save


def single(row):
    file = ROOT/'reaperturaC'/(row['key']+'.json')
    if not file.exists():
        save(file,replay(row,inspect,OLD))
    return json.loads(file.read_text())


if __name__=='__main__':
    jobs = [r for r in json.loads((ROOT/'cierresC.json').read_text()) if r['arm']=='40C' and r['value']]
    (ROOT/'reaperturaC').mkdir(exist_ok=True)
    rows = []
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.environ.get('NCPU','10'))) as pool:
        for j,row in enumerate(pool.map(single,jobs),1):
            rows.append(row)
            if j%10==0:
                print(j,len(jobs),round(time.monotonic()-start,1),flush=True)
    save(ROOT/'relecturaC.json',rows)
    print(len(rows),{k:sum(r[k] for r in rows) for k in ('matches','shortened','tail')})
