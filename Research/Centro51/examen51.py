"""Prueba sellada por mano, con recorte físico de todas las emisiones del candidato."""
import json,os,time
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from banco51 import BANK,ROOT,HERE,verify,records,save
from preparar51 import prior,pool_init
from extraer51 import job
from datos51 import inputs,group,cached
from combinaciones51 import infer,grid
from evaluar51 import evaluate,overview,ARMS,compare
from verificar51 import check
from sitio51 import hand

def sealed():
    verify()
    for line in (HERE/'codigo.sha256').read_text().splitlines():
        digest,file = line.split()
        if sha256((HERE/file).read_bytes()).hexdigest()!=digest:
            raise ValueError('Cambio posterior al cierre en '+file)
    for seal in ('pesos.sha256','red.sha256'):
        for line in (HERE/seal).read_text().splitlines():
            digest,file = line.split()
            if sha256((ROOT/file).read_bytes()).hexdigest()!=digest:
                raise ValueError('Pesos modificados en '+file)
    return sha256((HERE/'codigo.sha256').read_bytes()).hexdigest()

def test(task):
    seed,seal = task
    folder = BANK['examen'][0]
    dest = ROOT/'evaluadas'/f'{seed}.json'
    if dest.exists():
        assert json.loads(dest.read_text())['seal']==seal
        return
    start = time.monotonic()
    file = folder/f'{seed}.json'
    while not file.exists():
        if time.monotonic()-start>600.:
            raise TimeoutError(seed)
        time.sleep(3)
    cases = list(records(((folder,[seed]),)))
    assert len(cases)==12
    rows,measurements = [],[]
    for item in cases:
        _,r = item
        prior(item)
        job(item)
        d,e,h = cached(r)
        i = None
        if 'x' in d:
            i = len(measurements)
            measurements.append(inputs(d,e))
        rows.append(dict(r,prior=e,legacy=h,index=i,location=str(d['reason'])))
    if measurements:
        batch = group(measurements)
        opts = [infer(batch,j) for j in range(2)]
    results = []
    for r in rows:
        i = r['index']
        c = None if i is None else [v[i] for v in opts]
        result = evaluate(dict(r,clocks=c),folder)
        result['checked'] = check((folder,result))
        results.append(result)
    # No se calcula la posición verdadera hasta haber cerrado y verificado los 12 videos.
    geo = hand(('examen',seed))
    for r in results:
        r['site'] = geo.get(r['key'])
    save(dest,dict(seal=seal,rows=results))

def examine():
    seal = sealed()
    seeds = BANK['examen'][1]
    for sub in ('evaluadas','medidas','previa'):
        (ROOT/sub).mkdir(parents=True,exist_ok=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(test,[(s,seal) for s in seeds]),1):
            if i%10==0:
                print(i,'manos verificadas',round(time.monotonic()-start,1),flush=True)
    assert sealed()==seal
    rows = []
    for seed in seeds:
        packet = json.loads((ROOT/'evaluadas'/f'{seed}.json').read_text())
        assert packet['seal']==seal
        rows.extend(packet['rows'])
    assert len(rows)==len({r['key'] for r in rows})==len({r['sha256'] for r in rows})==2880
    assert sum(bool(r['T']) for r in rows)==1920
    assert all(r['checked']==(r['key'] if r['predictions']['51']['value'] else None) for r in rows)
    save(ROOT/'resultados-examen.json',rows)
    print(overview(rows,ARMS),compare(rows,'51','50'))

if __name__=='__main__':
    examine()
