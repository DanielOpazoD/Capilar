"""Tres finales de una misma onda. Demostrar igualdad de los píxeles antes de separarse."""
from unittest.mock import patch
from hashlib import sha256
import numpy as np
from scipy.optimize import brentq
from banco58 import BANK,ROOT,old,save
from banco57 import onda54
from banco55 import original,measure,preparar54

def physical(hand,r,t):
    curves,groups,w,debt,goal = original(hand,r,t)
    stop = r['stop']
    if r['variant']=='continua':
        return curves,groups,w,debt,goal
    stalled = np.minimum(t,stop)
    if r['variant']=='reanuda':
        stalled = np.maximum(stalled,t-r['delay'])
    q,g,u,d,_ = original(hand,r,stalled)
    return q,g,u,d,goal+r['delay'] if r['variant']=='reanuda' else None

def generate(k,s):
    folder,ids = BANK[k]
    file = folder/f'{s}.json'
    if file.exists():
        return
    with patch.dict(onda54.prev.old.BANK,final58=(folder,ids)):
        template = list(onda54.series('final58',s))[3]
    hand,_,spot,axis = onda54.geometry(template,0.)
    rng = np.random.default_rng([58145,s])
    cfg = dict(direction=float(rng.uniform(-np.pi,np.pi)),delay54=float(rng.uniform(.38,1.45)),
               tau54=float(rng.uniform(1.40,7.15)),shape54=float(rng.uniform(.86,1.76)),wave=True,
               spot_xy=spot.tolist(),axis_xy=axis.tolist())
    initial = dict(template,**cfg)
    def missing(t):
        return float(original(hand,initial,np.array([t]))[3][0])
    present = original(hand,initial,np.array([1.]))[4]
    level = float(rng.choice([.105,.11,.12,.16,.20,.24]))
    stop = brentq(lambda v: missing(v)-level,0.,present)
    delay = float(rng.uniform(.70,min(2.50,9.85-present)))
    # El máximo de luz cae junto a la pausa con idéntico calendario en las tres variantes.
    base = dict(initial,stop=stop,split=stop,resume=stop+delay,delay=delay,level=level,
                peak=stop+.35*delay,light_seconds=float(rng.uniform(.4,1.1)))
    rows = []
    for lit in (False,True):
        for state,group in [('continua','normal'),('parcial','parcial'),('reanuda','retoma')]:
            slot = len(rows)
            key = sha256(f'fase58/{s}/{slot}'.encode()).hexdigest()[:24]
            r = dict(base,key=key,variant=state,group=group,spec=lit,
                     sweep=base['sweep'] if lit else 0.,slot=slot)
            cam = onda54.CameraMotion(r)
            with patch.object(onda54,'fields',physical):
                rec = onda54.render(hand,r,folder/'clips',cam)
            path = folder/'clips'/(key+'.mp4')
            t,im,raw = onda54.decode(path)
            assert abs(t[-1]-r['start']-10.)<1.e-5
            if state=='parcial':
                assert rec['T'] is None and missing(stop)>.10
            else:
                assert 0.<rec['T']<=10. and abs(missing(rec['T']-(delay if state=='reanuda' else 0.))-.1)<1.e-6
            # La matriz precisa contiene los promedios RGB del decodificador utilizado por el lector.
            marks = [sha256(raw[t<=r['start']+sec+1.e-7].tobytes()).hexdigest() for sec in (stop,stop+delay)]
            rest = onda54.initial_frame(path)
            z = onda54.read(t,im,raw,rest)
            onda54.save_track(folder/(key+'.npz'),z)
            reference = measure(t,im,raw,rest)[0]['47']
            rows.append(dict(rec,marks58=marks,cuts={'10':{'47':reference}}))
        a,b,c = rows[-3:]
        assert a['marks58'][0]==b['marks58'][0]==c['marks58'][0] and b['marks58'][1]==c['marks58'][1]
    save(file,rows)

def terminal(k,s,h):
    generate(k,s)
    with patch.object(preparar54,'ROOT',ROOT),patch.dict(preparar54.BANK,{k:BANK[k]}):
        preparar54.work((k,s,h))
