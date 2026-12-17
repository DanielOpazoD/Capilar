"""Comparación por identidad, incluido el contrafactual sin geometría nueva."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,sys,json,time
from banco55 import verify,HERE,ROOT,BANK,EXAMS,save,files,pool_init
from previa55 import obtain,tag
from muestras55 import populate,dev,NAMES
from calibrar55 import apply
from candidato55 import decide,previous,first,SPACE,TIME,conflict
from examenB45 import isolated
from resumen49 import overview,compare

ARMS = ('54','sin_mapa','reloj','55')
WEIGHTS = (*NAMES,*['sesgo-'+k for k in (*NAMES,'previo')])
def sealed():
    verify()
    text = tag().encode()
    for key,folder in [('codigo',HERE)]+[(k,ROOT) for k in WEIGHTS]:
        b = (HERE/(key+'.sha256')).read_bytes()
        text += b
        for line in b.decode().splitlines():
            h,file = line.split()
            if sha256((folder/file).read_bytes()).hexdigest()!=h:
                raise ValueError('Cambió '+file)
    return sha256(text).hexdigest()

def evaluate(k,r):
    m = r['reader']
    e,d = previous(m)
    v,b = decide(m,False)
    w,_ = decide(m,False,TIME)
    assert bool(e)==bool(v)==bool(w)
    if e:
        assert e['at']==v['at']==w['at']
    orig = m
    if conflict(m):
        m = first(files(BANK[k][0],r)[0],m,SPACE)
    q,f = decide(m)
    if m is orig and e:
        assert q==v
    events = [e,w,v,q]
    pred = {name:isolated(x,r) for name,x in zip(ARMS,events,strict=True)}
    return dict(r,reader=m,predictions=pred,diag=f,before=d,bank=k,reordered=m is not orig)

def results(k,seal):
    pack = json.loads((ROOT/f'resultados-{k}.json').read_text())
    assert pack['seal']==seal
    return pack['rows']

def report(k,rows):
    print(k,len(rows),'anteriores',sum(r['reordered'] for r in rows),flush=True)
    for name,v in overview(rows,ARMS).items():
        added = sum(r['predictions'][name]['fp'] and not r['predictions']['54']['fp'] for r in rows)
        print(name,{g:v[g] for g in ['yes','ok','hits','mae','fp','early']},'nuevos',added,flush=True)

def main(keys):
    pool_init()
    pilot = set(keys)<=set(('piloto','ensayo'))
    h = 'piloto' if pilot else sealed()
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        for k in keys:
            if pilot:
                items = dev(k)
            else:
                assert k in EXAMS
                while not (ROOT/f'lector-{k}.json').exists():
                    time.sleep(2.)
                items = obtain(k)
                populate(items,k,pool)
            apply([r['reader'] for r in items],NAMES)
            out = [evaluate(k,r) for r in items]
            assert pilot or h==sealed()
            save(ROOT/f'resultados-{k}.json',dict(seal=h,rows=out))
            report(k,out)

if __name__=='__main__':
    main(sys.argv[1:] or EXAMS)
