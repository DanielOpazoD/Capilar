"""Cuánto se traslada la inversión del indicador al lector completo. Análisis adicional."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json,time,os
import numpy as np
from direccion55 import DIR,PEOPLE,LEVELS
from examen55 import sealed,pool_init,SPACE,previous,first,decide
from candidato55 import analyze
from resumen55 import dump

def worker(job):
    r = job
    path = DIR/'clips'/(r['key']+'.mp4')
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    m = analyze(path,SPACE)
    initial = previous(m)[0]
    updated = decide(first(path,m,SPACE))[0]
    return [v['t90'] if v else None for v in [initial,updated]]

def main():
    h = sealed()
    jobs = sum([json.loads((DIR/f'{i}.json').read_text()) for i in PEOPLE],[])
    with ProcessPoolExecutor(int(os.getenv('NCPU','10')),initializer=pool_init) as pool:
        a = []
        for i,v in enumerate(pool.map(worker,jobs),1):
            if i%100==0:
                print(i,flush=True)
            a.append(v)
    assert h==sealed()
    result = {}
    for j,name in enumerate(('54','55')):
        rows = []
        for i in range(0,len(a),8):
            for k in range(2):
                x,y = a[i+k][j],a[i+k+2][j]
                assert jobs[i+k]['T']==jobs[i+k+2]['T'] and jobs[i+k]['hand']==jobs[i+k+2]['hand']
                rows.append([x,y])
        common = [abs(x-y) for x,y in rows if x and y]
        result[name] = dict(pares=len(rows),ambos=len(common),solo_uno=sum(bool(x)!=bool(y) for x,y in rows),
             ninguno=sum(not(x or y) for x,y in rows),mediana=float(np.median(common)) if common else None,
             dif_medio_segundo=sum(v>=.5 for v in common),tomas_con_numero=sum(bool(v[j]) for v in a))
    print(result)
    dump('Inversion.json',result)

if __name__=='__main__':
    main()
