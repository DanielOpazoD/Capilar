"""Contrastar por video. Quedan aislados el cambio de reloj y el permiso de añadir cifras."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,sys,json,time
from banco57 import verify,HERE,ROOT,BANK,EXAMS,save,pool_init
from examen56 import sealed as older
from previa57 import obtain
from observacion57 import enrich
from candidato57 import decide,ARMS,apply,original
from examenB45 import isolated
from resumen49 import overview,compare

WEIGHTS = ('luz57','tejido','observado','confianza57')
def sealed():
    verify()
    text = older().encode()
    for key,folder in [('codigo',HERE)]+[(k,ROOT) for k in WEIGHTS]:
        b = (HERE/(key+'.sha256')).read_bytes()
        text += b
        for line in b.decode().splitlines():
            h,file = line.split()
            if sha256((folder/file).read_bytes()).hexdigest()!=h:
                raise ValueError('Cambió '+file)
    return sha256(text).hexdigest()

def evaluate(k,r):
    m,v,x = r['reader'],r.get('obs56'),r.get('obs57')
    p = r['predictions']['56']
    assert original(m,v)[0]==p['value']
    pred = {'56':p}
    for arm in ARMS[1:]:
        e,d = decide(m,v,x,arm)
        if p['value'] and e:
            assert p['value']['at']==e['at']
        pred[arm] = isolated(e,r)
    assert bool(p['value'])==bool(pred['reloj']['value'])
    assert not pred['vigilancia']['value'] or pred['vigilancia']['value']==pred['reloj']['value']
    return dict(r,predictions=pred,before=r['diag'],diag=d,bank=k)

def read(k,pool):
    rows = obtain(k)
    enrich(rows,BANK[k][0],pool)
    apply([(r['reader'],r['predictions']['56']['value'],r['obs56'],r['obs57']) for r in rows
           if r.get('obs57') and r.get('obs56')])
    return [evaluate(k,r) for r in rows]

def results(k,seal):
    q = json.loads((ROOT/f'resultados-{k}.json').read_text())
    assert q['seal']==seal
    return q['rows']

def report(k,rows):
    print(k,len(rows),flush=True)
    for arm,v in overview(rows,ARMS).items():
        added = sum(r['predictions'][arm]['fp'] and not r['predictions']['56']['fp'] for r in rows)
        print(arm,{g:v[g] for g in ('yes','ok','hits','mae','fp','early')},'nuevos',added,flush=True)

def main(keys):
    pool_init()
    pilot = set(keys)<=set(('piloto','ensayo'))
    h = 'piloto' if pilot else sealed()
    print(h,flush=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        for k in keys:
            assert pilot or k in EXAMS
            while not (ROOT/f'base-{k}.json').exists():
                time.sleep(2.)
            out = read(k,pool)
            assert pilot or h==sealed()
            save(ROOT/f'resultados-{k}.json',dict(seal=h,rows=out))
            report(k,out)

if __name__=='__main__':
    main(sys.argv[1:] or EXAMS)
