"""Manos nuevas para la comparación de 54 y 55 y control de la propagación."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from hashlib import sha256
import os,sys,json,time
import numpy as np
import preparar54
import banco54
import onda54
from banco54 import save,records
from replica54 import NEW,batch
from desfase54 import SECOND
from preparar51 import pool_init,files
from analizar47 import measure
from corregir53 import tag

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r55'
OUT = HERE.parents[2]/'outputs/Capilar-55'
SPLIT = dict(piloto=(1560001,48,12),ensayo=(1560501,40,6),examen=(1561001,240,12),
             transferencia=(1562001,120,4),limite=(1563001,48,4),desafio=(1564001,160,5),
             ondas=(1565001,144,6))
BANK = {k:(ROOT/k,range(i,i+n)) for k,(i,n,_) in SPLIT.items()}
EXAMS = tuple(BANK)[2:]

def verify():
    with patch.dict(banco54.BANK,{k:batch(k)[1:] for k in NEW}):
        extra = {'ola54':(None,onda54.HANDS),'ola2':(None,SECOND)}
        extra.update({'r55_'+k:v for k,v in BANK.items()})
        with patch.dict(banco54.BANK,extra):
            banco54.verify()

def fractions(hand,r,t):
    # Se mantienen las mismas trece bandas bajo la luz móvil incluso en las detenciones.
    y,j,w,d,goal = original(hand,r,t)
    if r['variant']=='nulo':
        return np.zeros_like(y),j,w,np.zeros_like(d),None
    if r['variant']=='parcial':
        f = r['remaining55']
        return f+(1.-f)*y,j,w,f+(1.-f)*d,None
    return y,j,w,d,goal

original = onda54.fields

def waves(name,seed):
    folder,ids = BANK[name]
    dest = folder/f'{seed}.json'
    if dest.exists():
        return
    with patch.dict(onda54.prev.old.BANK,frentes=(folder,ids)):
        raw = list(onda54.series('frentes',seed))
    rng = np.random.default_rng([55011,seed])
    delay = [.30,.75,1.50][(seed-ids.start)%3]
    cfg = dict(direction=float(rng.uniform(-np.pi,np.pi)),delay54=delay,
          tau54=float(rng.uniform(1.45,8.1)),shape54=float(rng.uniform(.78,1.85)),
          remaining55=float(rng.uniform(.104,.22)))
    hand,_,spot,axis = onda54.geometry(raw[2],0.)
    rows = []
    for j,k in enumerate(['uniforme','onda','uniforme','onda','nulo','parcial']):
        key = sha256(f'propaga55/{seed}/{j}'.encode()).hexdigest()[:24]
        r = dict(raw[2+int(j>=2)],**cfg,wave=j in (1,3,5),variant=k,key=key,
              group='normal' if j<4 else ('control' if j==4 else 'parcial'),
              spot_xy=spot.tolist(),axis_xy=axis.tolist())
        cam = onda54.CameraMotion(r)
        with patch.object(onda54,'fields',fractions):
            q = onda54.render(hand,r,folder/'clips',cam)
        assert cam.n==10*q['fps']
        path = folder/'clips'/(key+'.mp4')
        t,im,frames = onda54.decode(path)
        rest = onda54.initial_frame(path)
        z = onda54.read(t,im,frames,rest)
        onda54.save_track(folder/(key+'.npz'),z)
        old = measure(t,im,frames,rest)[0]['47']
        rows.append(dict(q,cuts={'10':{'47':old}}))
    assert np.ptp([r['T'] for r in rows[:4]])<1.e-8 and all(not r['T'] for r in rows[4:])
    save(dest,rows)

def compute(task):
    k,s,h = task
    if k in ('ondas','ensayo'):
        waves(k,s)
    else:
        with patch.dict(banco54.BANK,{k:BANK[k]}):
            banco54.render((k,s))
    with patch.object(preparar54,'ROOT',ROOT),patch.dict(preparar54.BANK,{k:BANK[k]}):
        preparar54.work((k,s,h))

def read(k):
    with patch.object(preparar54,'ROOT',ROOT),patch.dict(preparar54.BANK,{k:BANK[k]}):
        a = preparar54.read(k,tag())
    assert len(a)==SPLIT[k][1]*SPLIT[k][2]
    return a

def main(keys):
    verify()
    h = tag()
    code = sha256(Path(__file__).read_bytes()+Path(onda54.__file__).read_bytes()+h.encode()).hexdigest()
    jobs = []
    for k in keys:
        folder,ids = BANK[k]
        (folder/'clips').mkdir(exist_ok=True,parents=True)
        stamp = folder/'sello'
        if not stamp.exists():
            stamp.write_text(code)
        assert stamp.read_text()==code
        jobs.extend((k,i,h) for i in ids)
    for k in ['previa','vistas']:
        (ROOT/k).mkdir(parents=True,exist_ok=True)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','13')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(compute,jobs),1):
            if i%8==0 or i==len(jobs):
                print(i,jobs[i-1][0],round(time.monotonic()-start,1),flush=True)
    assert tag()==h

if __name__=='__main__':
    main(sys.argv[1:] or list(SPLIT))
