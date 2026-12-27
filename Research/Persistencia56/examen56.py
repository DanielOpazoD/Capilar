"""Contrastar por video. Quedan aislados el cambio de reloj y el permiso de añadir cifras."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,sys,json,time
from banco56 import verify,HERE,ROOT,BANK,EXAMS,save,pool_init
from examen55 import sealed as older
from previa56 import obtain
from muestras56 import map_batch
from memoria56 import predict_all
from respaldo56 import attach
from candidato56 import decide,previous,calibrate
from examenB45 import isolated
from resumen49 import overview,compare

ARMS = ('55','55T','reloj56','56')
WEIGHTS = ('memoria','testigo','ajuste')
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
    m = r.get('primera',r['reader'])
    v = r.get('obs56')
    a,b = previous(m)
    assert a==r['55']
    clock,_ = decide(m,v,False)
    e,d = decide(m,v)
    if a:
        assert clock==e and a['at']==e['at']
    else:
        assert not clock
    events = (a,r['55T'],clock,e)
    pred = {name:isolated(event,r) for name,event in zip(ARMS,events,strict=True)}
    return dict(r,reader=m,predictions=pred,diag=d,before=b,bank=k)

def read(k,pool):
    folder = BANK[k][0]
    rows = obtain(k)
    for j in range(0,len(rows),96):
        part = rows[j:j+96]
        for idx,ats,x in map_batch(part,folder,pool):
            batch = []
            for i,t,v in zip(idx,ats,predict_all(x),strict=True):
                r = part[i]
                m = r.get('primera',r['reader'])
                v['at'] = float(t)
                r['obs56'] = v
                batch.append((m,*previous(m),v))
            calibrate(batch)
    attach(rows,folder,pool)
    return [evaluate(k,r) for r in rows]

def results(k,seal):
    q = json.loads((ROOT/f'resultados-{k}.json').read_text())
    assert q['seal']==seal
    return q['rows']

def report(k,rows):
    print(k,len(rows),flush=True)
    for arm,v in overview(rows,ARMS).items():
        added = sum(r['predictions'][arm]['fp'] and not r['predictions']['55']['fp'] for r in rows)
        print(arm,{g:v[g] for g in ('yes','ok','hits','mae','fp','early')},'nuevos',added,flush=True)

def main(keys):
    pool_init()
    pilot = set(keys)<=set(('piloto','ensayo'))
    h = 'piloto' if pilot else sealed()
    print(h,flush=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        for k in keys:
            assert pilot or k in EXAMS
            while not (ROOT/f'previo-{k}.json').exists():
                time.sleep(2.)
            out = read(k,pool)
            assert pilot or h==sealed()
            save(ROOT/f'resultados-{k}.json',dict(seal=h,rows=out))
            report(k,out)

if __name__=='__main__':
    main(sys.argv[1:] or EXAMS)
