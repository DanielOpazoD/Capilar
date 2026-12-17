"""Puntuar cuatro estrategias en las mismas manos, una vez fijado el lector."""
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
import os,json,sys,time
from banco59 import verify,ROOT,HERE,BANK,EXAMS,files,pool_init,save
from examen58b import sealed as original,prev,isolated,load_track,equivalent
from resumen49 import overview,compare
from previa59 import obtain
from candidato59 import inspect,wants,decide,ARMS

WEIGHTS = ('huella59','ajuste59')
def sealed():
    h = original().encode()
    for k,folder in [('codigo',HERE)]+[(v,ROOT) for v in WEIGHTS]:
        seal = (HERE/(k+'.sha256')).read_bytes()
        h += seal
        for line in seal.decode().splitlines():
            digest,f = line.split()
            if sha256((folder/f).read_bytes()).hexdigest()!=digest:
                raise ValueError('Cambió '+f)
    return sha256(h).hexdigest()

def per_video(task):
    k,r = task
    m = r['reader']
    z = load_track(files(BANK[k][0],r)[1]) if wants(m) else None
    _,v,l,x,w = inspect(m,z)
    assert equivalent(prev.decide(m,v,l)[0],r['predictions']['57']['value']),r['key']
    pred = {}
    for key in ARMS:
        e,d = decide(m,v,l,x,w,key)
        pred[key] = isolated(e,r)
    if pred['58B']['value']:
        assert pred['58B']==pred['ampliacion'] and pred['59']==pred['reloj']
        assert pred['58B']['value']['at']==pred['59']['value']['at']
    else:
        assert pred['ampliacion']==pred['59'] and not pred['reloj']['value']
    return dict(r,obs56=v,obs57=l,x=x,w=w,predictions=pred,diag=d,bank=k)

def results(k,h):
    data = json.loads((ROOT/f'resultados-{k}.json').read_text())
    assert h==data['seal']
    return data['rows']

def main(pilot=False):
    verify()
    h = 'piloto' if pilot else sealed()
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        for k in (('piloto','ensayo') if pilot else EXAMS):
            while not (ROOT/f'base57-{k}.json').exists():
                time.sleep(2.)
            rows = list(pool.map(per_video,((k,r) for r in obtain(k)),chunksize=4))
            if not pilot:
                assert h==sealed()
            save(ROOT/f'resultados-{k}.json',dict(seal=h,rows=rows))
            print(k,len(rows),flush=True)
            if pilot:
                for a,q in overview(rows,ARMS).items():
                    print(a,[q[v] for v in ('yes','ok','hits','mae','fp')],flush=True)

if __name__=='__main__':
    main('piloto' in sys.argv)
