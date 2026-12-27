"""Comprobación física y comparación de la opción con reloj intacto en ambas muestras."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import csv,os,sys,json,time
import examen59 as first
from banco59 import HERE,OUT,save,pool_init
from banco59b import BANK,EXAMS,ROOT,verify,files
from previa59b import obtain
from candidato59 import decide as evaluate,run as read,prev,inspect,wants
from examen58b import equivalent,isolated,load_track
from resumen59 import changes,overview,DATA
from prueba_elegida59 import check

SELECTED = 'ampliacion'
ARMS = ('58B',SELECTED)

def tag():
    h = first.sealed().encode()
    for name in ['Replica.md','banco59b.py','previa59b.py','lectura59.py','prueba_elegida59.py']:
        h += (HERE/name).read_bytes()
    return sha256(h).hexdigest()

def second(job):
    k,r = job
    m = r['reader']
    z = load_track(files(BANK[k][0],r)[1]) if wants(m) else None
    _,v,l,x,w = inspect(m,z)
    assert equivalent(prev.decide(m,v,l)[0],r['predictions']['57']['value'])
    pred = {}
    for key in ARMS:
        e,d = evaluate(m,v,l,x,w,key)
        pred[key] = isolated(e,r)
    assert not pred['58B']['value'] or pred['58B']==pred[SELECTED]
    return dict(r,obs56=v,obs57=l,x=x,w=w,predictions=pred,diag=d,bank=k)

def selected(r):
    m = r['reader']
    e,d = evaluate(m,r.get('obs56'),r.get('obs57'),r.get('x'),r.get('w'),SELECTED)
    assert r['predictions'][SELECTED]==isolated(e,r)
    return dict(r,diag=d)

def main(replica):
    verify()
    seal = tag()
    root = ROOT if replica else first.ROOT
    data = {}
    dest = root/'pruebas-lectura'
    dest.mkdir(exist_ok=True)
    proof = []
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        for k in (EXAMS if replica else first.EXAMS):
            if replica:
                while not (root/f'base57-{k}.json').exists():
                    time.sleep(2.)
                records = list(pool.map(second,[(k,r) for r in obtain(k)],chunksize=5))
                save(root/f'resultados-{k}.json',dict(seal=seal,rows=records))
            else:
                records = list(map(selected,first.results(k,first.sealed())))
            data[k] = records
            jobs = [(root,k,r,seal) for r in records]
            proof.extend(pool.map(check,jobs))
            assert tag()==seal
            print(k,len(records),flush=True)
    rows = sum(data.values(),[])
    assert len(rows)==len({r['key'] for r in rows})==(1144 if replica else 3200)
    assert len({r['seed'] for r in rows})==(144 if replica else 416)
    for q,r in zip(proof,rows,strict=True):
        assert q['key']==r['key'] and q['closed']==bool(r['predictions'][SELECTED]['value'])
        assert q['waits']==sum(s['action']=='esperar' for s in r['diag']['trail'])
    def report(group):
        return dict(resumen=overview(group,ARMS),diferencias=changes(group,SELECTED))
    total = dict(**report(rows),eleccion=SELECTED,sello=seal,manos=len(set(r['seed'] for r in rows)),
       verificacion={a:sum(p.get(a,0) for p in proof) for a in ('closed','waits','repeat','veto','separate')},
       series={k:report(v) for k,v in data.items()},
       estratos={str(t):overview([r for r in rows if r['T'] and t<=r['T']<u],ARMS)
                 for t,u in [(0,3),(3,5),(5,8),(8,10.001)]})
    name = 'Replica' if replica else 'Elegido'
    save(DATA/(name+'.json'),total)
    print(total['diferencias'],total['verificacion'])
    with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['serie','mano','video','sha256','tipo','guante','dedos','brillo','T90_simulado_s',
            'T90_58B_s','T90_59_s','emision_s','error_s','acierto','falso','prematuro','ruta','motivo'])
        for r in rows:
            p,q = (r['predictions'][k] for k in ARMS)
            e = q['value']
            w.writerow([r[k] for k in ('bank','seed','key','sha256','variant','glove','n','spec','T')]+
                [(p['value'] or {}).get('t90'),(e or {}).get('t90'),e['at']-r['start'] if e else None,
                 q['error'],int(q['hit']),int(q['fp']),int(q['early']),r['diag']['route'],r['diag']['why']])

if __name__=='__main__':
    main('replica' in sys.argv)
