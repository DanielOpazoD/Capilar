"""Evaluación por mano con pesos y algoritmo cerrados antes de abrir ambos bancos."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,json,time
from preparar52 import prepare,read
from preparar51 import pool_init
from datos52 import arrange
from explorar52 import attach,sense
from evaluar52 import evaluate
from verificar52 import check
from banco52 import HERE,ROOT,BANK,verify,save,records

EXAMS = ('examen','transferencia')

def sealed():
    verify()
    for base,name in [(HERE,'codigo.sha256'),(ROOT,'red.sha256'),(ROOT,'pesos.sha256')]:
        for line in (HERE/name).read_text().splitlines():
            digest,file = line.split()
            if sha256((base/file).read_bytes()).hexdigest()!=digest:
                raise ValueError('Se modificó '+file)
    return sha256((HERE/'codigo.sha256').read_bytes()).hexdigest()

def path(seed):
    return ROOT/'evaluadas'/f'{seed}.json'

def examine(task):
    name,seed,seal = task
    dest = path(seed)
    if dest.exists():
        assert json.loads(dest.read_text())['seal']==seal
        return
    folder = BANK[name][0]
    jobs = [r for _,r in records(((folder,[seed]),))]
    assert len(jobs)==(12 if name=='examen' else 4)
    for r in jobs:
        prepare((name,folder,r))
    packets,batch = arrange(jobs)
    items = [dict(r,reader=p) for r,p in zip(jobs,packets,strict=True)]
    attach(items,sense(batch))
    rows = [evaluate(r) for r in items]
    for r in rows:
        r['proof'] = check((folder,r))
    save(dest,dict(seal=seal,rows=rows))

def results(name,seal):
    rows = []
    for seed in BANK[name][1]:
        d = json.loads(path(seed).read_text())
        assert d['seal']==seal
        rows.extend(d['rows'])
    return rows

def main():
    seal = sealed()
    (ROOT/'evaluadas').mkdir(exist_ok=True)
    (ROOT/'muestras').mkdir(exist_ok=True)
    tasks = [(name,seed,seal) for name in EXAMS for seed in BANK[name][1]]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(examine,tasks),1):
            if i%12==0:
                print(i,'manos comprobadas',round(time.monotonic()-start,1),flush=True)
    assert sealed()==seal
    banks = {name:results(name,seal) for name in EXAMS}
    a = sum(banks.values(),[])
    assert len(a)==len({r['key'] for r in a})==2688
    assert len({r['seed'] for r in a})==288
    assert sum(bool(r['T']) for r in a)==1824
    assert all(r['proof']['closed']==bool(r['predictions']['52']['value']) for r in a)
    assert all(r['proof']['postponed']==bool(r['diag']['wait']) for r in a)
    for name,rows in banks.items():
        save(ROOT/f'resultados-{name}.json',rows)
    print('Bancos completos',seal)

if __name__=='__main__':
    main()
