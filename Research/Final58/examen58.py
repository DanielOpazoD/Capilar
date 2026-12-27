"""Contrastar por video. Quedan aislados el cambio de reloj y el permiso de añadir cifras."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,sys,json,time
from banco58 import verify,HERE,ROOT,BANK,EXAMS,save,pool_init
from orden57 import tag as older
from previa58 import obtain
from banco45 import load_track
from banco58 import files
from verificar57 import equivalent
from candidato58 import decide,ARMS,prev,inspect
from examenB45 import isolated
from resumen49 import overview,compare

WEIGHTS = ("ventana58","media58","campo58","ajuste58")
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
    p = r['predictions']['57']
    base,diag = prev.decide(m,v,x)
    assert equivalent(base,p['value']),r['key']
    p = isolated(base,r)
    pred = {'57':p}
    for arm in ARMS[1:]:
        e,d = decide(m,v,x,r.get("x"),arm)
        if p['value'] and e:
            assert p['value']['at']==e['at']
        pred[arm] = isolated(e,r)
    assert bool(p['value'])==bool(pred['reloj']['value'])
    assert not pred['vigilancia']['value'] or pred['vigilancia']['value']==pred['reloj']['value']
    return dict(r,predictions=pred,before=r['diag'],diag=d,bank=k)

def per_video(task):
    k,r = task
    m = r['reader']
    if prev.previous(m)[0] or prev.eligible(m):
        _,v,l,x = inspect(m,load_track(files(BANK[k][0],r)[1]))
        r.update(obs56=v,obs57=l,x=x)
    return evaluate(k,r)

def read(k,pool):
    # Las redes y los bosques reciben exactamente una toma también en el laboratorio.
    return list(pool.map(per_video,((k,r) for r in obtain(k)),chunksize=5))

def results(k,seal):
    q = json.loads((ROOT/f'resultados-{k}.json').read_text())
    assert q['seal']==seal
    return q['rows']

def report(k,rows):
    print(k,len(rows),flush=True)
    for arm,v in overview(rows,ARMS).items():
        added = sum(r['predictions'][arm]['fp'] and not r['predictions']['57']['fp'] for r in rows)
        print(arm,{g:v[g] for g in ('yes','ok','hits','mae','fp','early')},'nuevos',added,flush=True)

def main(keys):
    pool_init()
    pilot = set(keys)<=set(('piloto','ensayo'))
    h = 'piloto' if pilot else sealed()
    print(h,flush=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        for k in keys:
            assert pilot or k in EXAMS
            while not (ROOT/f'base57-{k}.json').exists():
                time.sleep(2.)
            out = read(k,pool)
            assert pilot or h==sealed()
            save(ROOT/f'resultados-{k}.json',dict(seal=h,rows=out))
            report(k,out)

if __name__=='__main__':
    main(sys.argv[1:] or EXAMS)
