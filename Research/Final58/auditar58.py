"""Certificar el lector elegido, incluidas las cifras que el veto descartado habría retirado."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import json,os,time
import verificar58 as audit
import candidato58 as engine
from examen58 import sealed,results,EXAMS,ROOT,HERE,save,pool_init

def check(task):
    k,r,h = task
    def clock(*args):
        return engine.decide(*args,arm='reloj')
    m,v,l,x = r['reader'],r.get('obs56'),r.get('obs57'),r.get('x')
    e,d = clock(m,v,l,x)
    p = r['predictions']['reloj']
    assert p['value']==e
    previous = r['predictions']['58']['value']
    if e==previous and d==r['diag']:
        data = json.loads((ROOT/'pruebas'/(r['key']+'.json')).read_text()) if (e or d['wait'] or 'veto_at' in d) else None
        if data:
            assert data['seal']==h
            return data['proof']
    item = dict(r,diag=d,predictions={'58':p})
    with patch.multiple(audit,ROOT=ROOT/'elegido',decide=clock,run=lambda path:engine.run(path,'reloj')):
        return audit.check((k,item,h))

def main():
    h = sealed()
    assert json.loads((HERE/'datos/Resultados.json').read_text())['eleccion']=='reloj'
    (ROOT/'elegido/pruebas').mkdir(exist_ok=True,parents=True)
    pool_init()
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        tasks = [(k,r,h) for k in EXAMS for r in results(k,h)]
        proofs = list(pool.map(check,tasks,chunksize=6))
    for q,(_,r,_) in zip(proofs,tasks,strict=True):
        assert q['key']==r['key'] and q['closed']==bool(r['predictions']['reloj']['value'])
    numbers = {k:sum(q.get(k,0) for q in proofs) for k in ('closed','waits','repeat','veto','separate')}
    save(HERE/'datos/Cortes-reloj.json',numbers)
    print(numbers)

if __name__=='__main__':
    main()
