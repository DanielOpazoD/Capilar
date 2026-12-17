"""Reproducir solo las rutas modificadas, guardar en paralelo las cifras originales."""
import json,os
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import verificar53
from banco53 import HERE,ROOT,BANK,EXAMS,save
from examen53 import sealed,results,ALL
from evaluar53 import evaluate
from preparar51 import pool_init,files
from orden53 import chronological,conflict,run

FOLDER = ROOT/'orden'

def tag():
    seal = sealed()
    for line in (HERE/'orden.sha256').read_text().splitlines():
        h,k = line.split()
        if sha256((HERE/k).read_bytes()).hexdigest()!=h:
            raise ValueError('Cambió '+k)
    return sha256(seal.encode()+(HERE/'orden.sha256').read_bytes()).hexdigest()

def verify(task):
    name,r,h = task
    dest = FOLDER/(r['key']+'.json')
    folder = BANK[name][0]
    path = files(folder,r)[0]
    before = r['reader']
    after = chronological(path,before)
    fixed = evaluate(dict(r,reader=after))
    # Mantener el comparador original de 52 sobre la grabación completa.
    for k in ('52','reloj'):
        fixed['predictions'][k] = r['predictions'][k]
    fixed['before'] = r['before']
    with patch.object(verificar53,'run',run):
        fixed['proof'] = verificar53.check((folder,fixed))
    save(dest,dict(row=fixed,tag=h,changed=after is not before))
    return int(after is not before)

def revised(name,orig,h):
    for r in orig:
        if conflict(r['reader']):
            packet = json.loads((FOLDER/(r['key']+'.json')).read_text())
            assert packet['tag']==h
            yield packet['row']
        else:
            assert not r['proof'].get('incident'),r['key']
            yield r

def main():
    seal,h = sealed(),tag()
    FOLDER.mkdir(exist_ok=True)
    jobs = [(k,r,h) for k in ALL for r in results(k,seal) if conflict(r['reader'])]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        changed = sum(pool.map(verify,jobs))
    print('coincidencias de dos lectores',len(jobs),'cambios',changed)
    for k in ALL:
        a = list(revised(k,results(k,seal),h))
        for r in a:
            assert r['proof']['closed']==bool(r['predictions']['53']['value'])
            assert r['proof']['postponed']==bool(r['diag']['wait'])
        save(ROOT/('orden-'+k+'.json'),a)
    assert tag()==h

if __name__=='__main__':
    main()
