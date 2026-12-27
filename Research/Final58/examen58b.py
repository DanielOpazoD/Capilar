"""Réplica ciega. Mantener separadas las predicciones de la elección original."""
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
import os,json,time
from banco58b import verify,ROOT,HERE,BANK,EXAMS,files,pool_init,save
from examen58 import sealed as original,inspect,prev,isolated,load_track,equivalent
from previa58b import obtain
from candidato58b import decide,ARMS

def sealed():
    h = original()
    seal = (HERE/'replica.sha256').read_bytes()
    for line in seal.decode().splitlines():
        digest,f = line.split()
        if sha256((HERE/f).read_bytes()).hexdigest()!=digest:
            raise ValueError('Cambió '+f)
    return sha256(h.encode()+seal).hexdigest()

def per_video(task):
    k,r = task
    m = r['reader']
    v,l,x = r.get('obs56'),r.get('obs57'),None
    if prev.previous(m)[0] or prev.eligible(m):
        _,v,l,x = inspect(m,load_track(files(BANK[k][0],r)[1]))
    pred = {}
    for key in ARMS:
        e,d = decide(m,v,l,x,key)
        pred[key] = isolated(e,r)
    assert equivalent(pred['57']['value'],r['predictions']['57']['value'])
    assert not pred['reloj']['value'] or pred['reloj']==pred['58B']
    return dict(r,obs56=v,obs57=l,x=x,predictions=pred,diag=d,bank=k)

def results(k,h):
    data = json.loads((ROOT/f'resultados-{k}.json').read_text())
    assert h==data['seal']
    return data['rows']

def main():
    verify()
    h = sealed()
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        for k in EXAMS:
            while not (ROOT/f'base57-{k}.json').exists():
                time.sleep(2.)
            rows = list(pool.map(per_video,((k,r) for r in obtain(k)),chunksize=6))
            assert h==sealed()
            save(ROOT/f'resultados-{k}.json',dict(seal=h,rows=rows))
            print(k,len(rows),flush=True)

if __name__=='__main__':
    main()
