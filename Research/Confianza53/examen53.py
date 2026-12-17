"""Examen sellado por manos enteras. Comparar los lectores antes de puntuar."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,json,time,sys
from preparar51 import pool_init,files
from banco45 import load_track
from banco53 import HERE,ROOT,BANK,EXAMS,verify,save,records
from observar53 import source,assemble
from candidato53 import estimate
from testigo53 import attach
from evaluar53 import evaluate
from verificar53 import check
from examen52 import sealed as previous

ALL = (*EXAMS,'desafio')

def sealed():
    verify()
    previous()
    for base,name in [(HERE,'codigo.sha256')]+[(ROOT,k+'.sha256') for k in ('red','pesos','consejo')]:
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
    assert len(jobs)==dict(examen=12,desafio=5).get(name,4)
    for r in jobs:
        source((name,folder,r))
    items,b = assemble(jobs)
    estimate([r['reader'] for r in items],b)
    for r in items:
        m = r['reader']
        if m['calls']:
            video,track = files(folder,r)
            attach(m,b,video,load_track(track))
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

def main(names):
    assert set(names)<=set(ALL)
    seal = sealed()
    (ROOT/'evaluadas').mkdir(exist_ok=True)
    tasks = [(name,seed,seal) for name in names for seed in BANK[name][1]]
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','8')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(examine,tasks),1):
            if i%16==0:
                print(i,'manos comprobadas',round(time.monotonic()-start,1),flush=True)
    assert sealed()==seal
    banks = {name:results(name,seal) for name in names}
    a = sum(banks.values(),[])
    assert len(a)==len({r['key'] for r in a})
    assert len({r['seed'] for r in a})==len(tasks)
    assert all(r['proof']['closed']==bool(r['predictions']['53']['value']) for r in a)
    assert all(r['proof']['postponed']==bool(r['diag']['wait']) for r in a)
    for name,rows in banks.items():
        if name in ('examen','transferencia','desafio'):
            assert sum(bool(r['T']) for r in rows)==dict(examen=1920,transferencia=360,desafio=480)[name]
        save(ROOT/f'resultados-{name}.json',rows)
    print('Bancos completos',seal)

if __name__=='__main__':
    main(sys.argv[1:] or ALL)
