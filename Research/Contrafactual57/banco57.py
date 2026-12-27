"""Simulación de persistencia y luz móvil. No se usa la trayectoria de la luz en la predicción."""
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import numpy as np
import os,time,sys
import banco55 as old
import banco56 as prior
import onda54
from banco55 import measure,save,tag,files,pool_init
from replica55 import IDS
from direccion55 import PEOPLE

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]/'build/r57'
OUT = HERE.parents[2]/'outputs/Capilar-57'
SPLIT = dict(piloto=(1580001,16,12),ensayo=(1580501,12,8),examen=(1581001,192,12),
   transferencia=(1582001,80,4),limite=(1583001,40,4),desafio=(1584001,112,5),
   luz=(1585001,144,8),doble=(1586001,48,8))
BANK = {k:(ROOT/k,range(a,a+b)) for k,(a,b,_) in SPLIT.items()}
EXAMS = tuple(BANK)[2:]

def verify():
    with patch.dict(prior.BANK,{'p57_'+k:v for k,v in BANK.items()}):
        prior.verify()
    assert sum(len(BANK[k][1])*SPLIT[k][2] for k in EXAMS)==4880
    assert sum(len(BANK[k][1]) for k in EXAMS)==616

def light(name,seed):
    folder,ids = BANK[name]
    dest = folder/f'{seed}.json'
    if dest.exists():
        return
    with patch.dict(onda54.prev.old.BANK,luz57=(folder,ids)):
        template = list(onda54.series('luz57',seed))[3]
    hand,_,spot,axis = onda54.geometry(template,0.)
    original = hand.light
    rng = np.random.default_rng([570011,seed])
    angle = float(rng.uniform(-np.pi,np.pi))
    direction = np.array([np.cos(angle),np.sin(angle)])
    width = float(rng.uniform(.6,1.95))
    peak = float(rng.uniform(1.6,6.9))
    reach = float(rng.uniform(5.5,9.5))
    cfg = dict(direction=float(rng.uniform(-np.pi,np.pi)),delay54=float(rng.uniform(.3,1.5)),
        tau54=float(rng.uniform(1.15,8.6)),shape54=float(rng.uniform(.8,1.85)),
        remaining55=float(rng.uniform(.101,.245)),peak56=peak,width56=width,angle56=angle,
        spot_xy=spot.tolist(),axis_xy=axis.tolist())
    double = name=='doble'
    gap = float(rng.uniform(1.5,2.9))
    if double:
        peak = float(rng.uniform(1.2,5.5))
        cfg.update(peak56=peak,tint=rng.uniform(.68,1.28,3).tolist(),knee=float(rng.uniform(.25,.70)),auto=True)
    cfg.update(double57=double,gap57=gap,reach57=reach)
    def gloss(r,t,w):
        idx,x,y,_,_ = original(r,t,w)
        pos = np.clip((t-peak)/(width*1.8),-1.,1.)
        bright = (t>=0)*r['sweep']*np.exp(-.5*((t-peak)/width)**2)
        if double:
            bright += (t>=0)*r['sweep']*.78*np.exp(-.5*((t-peak-gap)/(.72*width))**2)
            pos = np.sin(np.pi*(t-peak)/gap)
        trail = (reach*r['sense']*pos)[:,None]*direction
        return idx,x,y,bright.astype('f'),trail.astype('f')
    rows = []
    for j,k in enumerate(['onda']*4+['nulo','nulo','parcial','parcial']):
        key = sha256(f'reconstruir/{seed}/{j}'.encode()).hexdigest()[:24]
        r = dict(template,**cfg,variant=k,key=key,spec=j!=0,wave=k!='nulo',
            group='normal' if j<4 else ('control' if j<6 else 'parcial'),
            sweep=template['sweep'] if j else 0.,sense=[0,1,-1,0,1,-1,1,-1][j],slot=j)
        cam = onda54.CameraMotion(r)
        with patch.object(onda54,'fields',old.fractions),patch.object(hand,'light',gloss):
            q = onda54.render(hand,r,folder/'clips',cam)
        path = folder/'clips'/(key+'.mp4')
        t,im,raw = onda54.decode(path)
        rest = onda54.initial_frame(path)
        z = onda54.read(t,im,raw,rest)
        onda54.save_track(folder/(key+'.npz'),z)
        baseline = measure(t,im,raw,rest)[0]['47']
        rows.append(dict(q,cuts={'10':{'47':baseline}}))
    assert np.ptp([r['T'] for r in rows[:4]])<1.e-7 and 0.<rows[0]['T']<10.
    assert not any(r['T'] for r in rows[4:])
    save(dest,rows)

def compute(job):
    k,seed,h = job
    with patch.dict(old.BANK,BANK),patch.object(old,'ROOT',ROOT):
        if k in ('ensayo','luz','doble'):
            light(k,seed)
            with patch.object(old.preparar54,'ROOT',ROOT),patch.dict(old.banco54.BANK,{k:BANK[k]}):
                old.preparar54.work((k,seed,h))
        else:
            old.compute(job)

def main(keys):
    verify()
    h = tag()
    code = sha256(Path(__file__).read_bytes()+Path(onda54.__file__).read_bytes()+Path(old.__file__).read_bytes()+h.encode()).hexdigest()
    for folder in ('previa','vistas'):
        (ROOT/folder).mkdir(exist_ok=True,parents=True)
    tasks = []
    for k in keys:
        folder,ids = BANK[k]
        (folder/'clips').mkdir(exist_ok=True,parents=True)
        stamp = folder/'sello'
        if not stamp.exists():
            stamp.write_text(code)
        assert stamp.read_text()==code
        tasks.extend((k,i,h) for i in ids)
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','14')),initializer=pool_init) as pool:
        for j,_ in enumerate(pool.map(compute,tasks),1):
            if j%8==0 or j==len(tasks):
                print(j,tasks[j-1][0],round(time.monotonic()-start,1),flush=True)
    assert h==tag()

if __name__=='__main__':
    main(sys.argv[1:] or list(BANK))
