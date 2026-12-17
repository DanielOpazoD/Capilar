"""Examen ciego. Decidir exclusivamente con imágenes y marcas de tiempo."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json,os,sys,time
import banco60 as main
import banco60b as replica
from banco60 import HERE,ROOT,files,save,pool_init
from previa60 import obtain
from previa60b import obtain as other
from lectura59 import tag as original
from examen58b import equivalent,isolated,load_track
from resumen49 import overview,compare
from candidato60 import earlier,inspect,prev,wants,compute,decide,ARMS,BASE
WEIGHTS = ('curva60','selector60')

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
    folder,k,r,arms = task
    m = r['reader']
    path,track = files(folder,r)
    z = load_track(track) if wants(m) else None
    _,v,l,x,w = inspect(m,z)
    retry = not equivalent(prev.decide(m,v,l)[0],r['predictions']['57']['value'])
    if retry:
        # Un bosque puede elegir una hoja vecina por redondeo en lote.
        # Verificar el ejecutable unitario en las dos versiones heredadas.
        from orden57 import run as single57
        from candidato59 import run as single59
        from verificar59 import equivalent as exact59
        assert equivalent(prev.decide(m,v,l)[0],single57(path)[0]),r['key']
        assert exact59(earlier(m,v,l,x,w,BASE)[0],single59(path,BASE)[0]),r['key']
        print('recalculado individualmente',r['key'],flush=True)
    pack = compute(z,lambda:prev.decode(path),m,v,l,x,w,control='comun' in arms)
    pred = {}
    e0,d0 = earlier(m,v,l,x,w,BASE)
    for key in arms:
        e,d = decide(m,v,l,x,w,pack,key)
        if e0:
            assert e and e['onset']==e0['onset'] and e['at']==e0['at']
        if (key=='extra' and e0) or key=='59':
            assert e==e0
        if not e0 and e:
            assert key in ('60','extra') and not d0['wait'] and 'veto_at' not in d0
        pred[key] = isolated(e,r)
    return dict(r,replay57=retry,obs56=v,obs57=l,x=x,w=w,pack=pack,predictions=pred,bank=k)

def results(root,k,h):
    data = json.loads((root/f'resultados-{k}.json').read_text())
    assert h==data['seal']
    return data['rows']

def run(pilot=False,repeat=False):
    bank = replica if repeat else main
    bank.verify()
    if repeat:
        from elegido60 import SELECTED,tag
        arms = tuple(dict.fromkeys(('59',SELECTED)))
        h = tag()
    else:
        arms = ARMS
        h = 'piloto' if pilot else sealed()
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','7')),initializer=pool_init) as pool:
        for k in (('piloto','ensayo') if pilot else bank.EXAMS):
            while not (bank.ROOT/f'base57-{k}.json').exists():
                time.sleep(2.)
            samples = (other if repeat else obtain)(k)
            jobs = [(bank.BANK[k][0],k,r,arms) for r in samples]
            rows = list(pool.map(per_video,jobs,chunksize=3))
            if not pilot:
                assert h==(tag() if repeat else sealed())
            save(bank.ROOT/f'resultados-{k}.json',dict(seal=h,rows=rows))
            print(k,len(rows),round(time.monotonic()-start,1),flush=True)
            if pilot:
                for name,q in overview(rows,arms).items():
                    print(name,[q[t] for t in ('yes','ok','hits','mae','fp')],flush=True)

if __name__=='__main__':
    run('piloto' in sys.argv,'replica' in sys.argv)
