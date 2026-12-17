"""Dominio de interés. Pulpejos con blanqueamiento, pausa o recuperación incompleta."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json,os,time
import numpy as np
import torch
from banco47 import ROOT,Pair,baseline,brentq,curve,save,save_track,decode,read,initial_frame
from analizar47 import measure
from examenB45 import isolated
import mapa47

WINDOW = ROOT/'plazo'
SEEDS = range(1476001,1476145)

def trials(seed):
    with patch.object(mapa47,'HANDS',SEEDS):
        r = list(mapa47.trials(seed))[3]
    rng = np.random.default_rng([47601,seed])
    if rng.uniform()<.45:
        r.update(spec=False,sweep=0.)
    r['spot'] = float(rng.uniform(.01,.18))
    t = r['duration']
    delay = float(rng.uniform(.65,min(3.5,9.95-t)))
    for k,level in (('normal',.11),('retoma',.11),('parcial',.11),('parcial',.24)):
        s = float(brentq(lambda x:float(baseline(x,r))-level,0.,t))
        target = t if k=='normal' else t+delay if k=='retoma' else None
        row = dict(r,T=target,group=k,delay=delay,stop=s,level=level,split=s,resume=s+delay,
                   key=sha256(f'practica-{seed}-{k}-{level}'.encode()).hexdigest()[:24])
        assert target is None and curve(10.,row)>.10 or target and target<10. and abs(curve(target,row)-.10)<1.e-6
        yield row

def work(seed):
    torch.set_num_threads(1)
    dest = WINDOW/f'{seed}.json'
    if dest.exists():
        return
    rows = list(trials(seed))
    scene = Pair(rows[0])
    readings = []
    for item in rows:
        r = scene.render(item,WINDOW/'clips')
        path = WINDOW/'clips'/(r['key']+'.mp4')
        t,im,raw = decode(path)
        rest = initial_frame(path)
        assert abs(t[-1]-r['start']-10.)<1.e-4
        save_track(WINDOW/(r['key']+'.npz'),read(t,im,raw,rest))
        r['cuts'] = {}
        for limit in (8,10):
            n = len(t)-(10-limit)*r['fps']
            e = measure(t[:n],im[:n],raw[:n],rest)[0]
            r['cuts'][str(limit)] = {k:e[k] for k in ('46','47')}
        readings.append(r)
    save(dest,readings)

def assess():
    rows = [r for seed in SEEDS for r in json.loads((WINDOW/f'{seed}.json').read_text())]
    out = {}
    for limit in (8,10):
        d = {}
        for k in ('46','47'):
            values = [isolated(r['cuts'][str(limit)][k],r) for r in rows]
            v = [a for a in values if a['ok']]
            d[k] = dict(yes=sum(r['T'] is not None and r['T']<=limit for r in rows),
                   negatives=sum(r['T'] is None for r in rows),after=sum((r['T'] or 0)>limit for r in rows),
                   ok=len(v),hits=sum(a['hit'] for a in v),fp=sum(a['fp'] for a in values),
                   early=sum(a['early'] for a in values),mae=float(np.mean([a['error'] for a in v])) if v else None,
                   hit5=sum(a['hit'] and a['late']<5 for a in v),
                   wrong89=sum(a['fp'] and r['level']==.11 and r['group']=='parcial' for r,a in zip(rows,values)))
        out[str(limit)] = d
    save(WINDOW/'resumen.json',out)
    print(out,flush=True)

if __name__=='__main__':
    (WINDOW/'clips').mkdir(exist_ok=True,parents=True)
    stamp = WINDOW/'sello'
    digest = sha256(Path(__file__).read_bytes()+Path(mapa47.__file__).read_bytes()).hexdigest()
    if not stamp.exists():
        stamp.write_text(digest)
    assert stamp.read_text()==digest
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','10'))) as pool:
        for i,_ in enumerate(pool.map(work,SEEDS),1):
            if i%12==0:
                print(i,round(time.monotonic()-start,1),flush=True)
    assess()
