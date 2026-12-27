"""Puntuar por separado la corrección, el control de sitio y la decisión completa."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import json,os,sys
import numpy as np
from banco45 import load_track
from examenB45 import isolated
from resumen49 import overview,compare
from banco51 import BANK,ROOT,HERE,save
from candidato51 import dispatch
from datos51 import cached
from combinaciones51 import load
from preparar51 import cases,pool_init
from verificar51 import check
ARMS = ('50','51T','anatomico','51')

def evaluate(r,folder):
    e,h,c = r['prior'],r['legacy'],r['clocks']
    values = {'50':e}
    reason = r['location']
    if c is None:
        values.update({k:e for k in ARMS[1:]})
    else:
        d,_,_ = cached(r)
        m = load_track(folder/(r['key']+'.npz'))['m']
        for arm,j,allowed in [('51T',0,False),('anatomico',1,True),('51',0,True)]:
            site = (d['base']+(d['shift'] if j==0 else 0.)).tolist()
            values[arm],code = dispatch(e,h,c[j],m,site,allowed)
            if arm=='51':
                reason = code
            if code=='adicional':
                assert dispatch(e,h,dict(c[j],has=0.),m,site,allowed)[0]==e
            if code=='ajuste':
                assert dispatch(e,h,dict(c[j],has=0.,p=0.,p0=0.),m,site,allowed)[0]==values[arm]
    pred = {k:isolated(v,r) for k,v in values.items()}
    assert not e or pred['51']['value']
    return dict(r,why=reason,predictions=pred)

def results(name,replay=False):
    a = load(name)
    folders = {r['key']:f for f,r in cases(name)}
    rows = [evaluate(r,folders[r['key']]) for r in a]
    save(ROOT/f'resultados-{name}.json',rows)
    s = overview(rows,ARMS)
    print(name,[(arm,p['ok'],p['hits'],round(p['mae'],4),p['fp']) for arm,p in s.items()],flush=True)
    print(compare(rows,'51','50'),flush=True)
    print(Counter(r['why'] for r in rows if r['T']),flush=True)
    if replay:
        tasks = [(folders[r['key']],r) for r in rows if r['predictions']['51']['value']]
        with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
            files = list(pool.map(check,tasks))
        assert len(set(files))==len(tasks)
        save(ROOT/f'cierres-{name}.json',files)
        print(len(files),'cierres verificados',flush=True)
    return rows

if __name__=='__main__':
    for name in sys.argv[1:]:
        if name not in ('piloto','desafio'):
            raise ValueError('Usar examen51 para la prueba cerrada')
        results(name,name=='piloto')
