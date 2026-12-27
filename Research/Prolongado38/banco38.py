"""Velocidades de perfusión diferentes sin acelerar la cámara, el ruido ni los reflejos."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import sys
import time
import numpy as np
from scipy.optimize import brentq
import torch
from banco37 import curve as previous, Scene, prior
from observar38 import ROOT, observe, decode, AXIS

BANKS = {'curso':(1010001,384),'ajuste':(1020001,120),'examen':(1030001,320),'reto':(1040001,80)}
MARGINS = (1.,3.,4.5)


def seeds(bank):
    start,n = BANKS[bank]
    return range(start,start+n)


def curve(t,r):
    if r['T'] and r['mixed']:
        a = np.maximum(0.,np.asarray(t))/r['T']
        # Dos ritmos que coinciden en 10 % en t=T. Mezcla continua distinta en examen.
        return r['fraction']*10.**(-a**r['slow'])+(1.-r['fraction'])*10.**(-a**r['fast'])
    return previous(t,r)


class Long(Scene):
    def profile(self,t,r):
        return curve(t,r)


def spec(bank,seed):
    assert seed in seeds(bank)
    j = seed-BANKS[bank][0]
    g = np.random.default_rng([38110,seed])
    test = bank in ('examen','reto')
    base = next(prior(seed,'examen' if test else 'forma'))
    hard = bool(g.random()<.25 or bank=='reto')
    if hard:
        base.update(sweep=g.uniform(.12,.40),peak=g.uniform(.1,3.),tint=g.uniform(.81,1.19,3).tolist())
    elif j%7==0:
        base.update(spot=0.,sweep=0.)
    if bank=='curso':
        # Dos velocidades por mano, sin relación fija con la forma ni la luz.
        base.update(width=int(g.choice([108,144],p=[.84,.16])),fps=int(g.choice([20,24])))
        targets = [g.uniform(10.,18.),g.uniform(3.,14.)]
    else:
        lo = 10. if j%10<5 else (12. if j%10<8 else 14.)
        targets = [g.uniform(lo,lo+2.)]
        if j%8 in (0,3,5) and bank!='reto':
            targets.append(g.uniform(1.,10.))
    for slot,t in enumerate(targets):
        if bank=='reto':
            t = g.uniform(16.5,23.)
        mix = bool(g.random()<.24)
        knot = g.uniform(3.4,5.6)
        pivot = g.uniform(8.2,13.7)
        common = bool(not mix and g.random()<.36 and .54<(t-knot)/(pivot-knot)<1.69)
        r = dict(base,seed=seed,slot=slot,T=t,common=common,kind='positivo',
                 shape=float(g.uniform(.74,1.80) if g.random()<.85 else 0.),
                 knot=knot,pivot=pivot,mixed=mix,intense=hard,
                 fast=g.uniform(1.45,2.02) if test else g.uniform(1.28,1.85),
                 slow=g.uniform(.65,1.04) if test else g.uniform(.74,1.12),
                 fraction=g.uniform(.21,.72),noise=380000000+seed*2+slot,
                 neighbor=bool(g.integers(2)),replica=False)
        r['spot'] *= 1.5
        fps = r['fps']
        if bank=='curso':
            cuts = {'total':g.uniform(27.,34.5)}
            kinds = ['positivo']
        elif bank=='reto':
            r.update(tempo=g.uniform(4.,10.),floor=g.uniform(.12,.31),neighbor=True)
            cuts = {'fijo_11':11.,'fijo_14':14.,'fijo_16':16.}
            kinds = ['muyLento','incompleto','control']
        else:
            t99 = brentq(lambda u:float(curve(u,r))-.01,t,120.)
            r['t99'] = t99
            cuts = {'antes':t-.50,'fijo':16.,'azar':g.uniform(8.,27.)}
            for label,origin in [('t90',t),('t99',t99)]:
                cuts.update({f'{label}_{dt:g}':origin+dt for dt in MARGINS})
            kinds = ['positivo','control'] if slot==0 else ['positivo']
        counts = {k:round(r['start']*fps)+int(np.floor(v*fps+1.e-7))+1 for k,v in cuts.items()}
        size = min(max(counts.values()),40*fps)
        r.update(counts=counts,length=(size-round(r['start']*fps))/fps)
        for kind in kinds:
            key = sha256(f'cap38/{bank}/{seed}/{slot}/{kind}'.encode()).hexdigest()[:24]
            pos = kind in ('positivo','muyLento')
            yield dict(r,key=key,kind=kind,T=t if pos else None,t99=r.get('t99') if pos else None)


def one(job):
    bank,seed = job
    dest = ROOT/bank/f'{seed}.npz'
    if dest.exists():
        return
    torch.set_num_threads(1)
    rows = list(spec(bank,seed))
    scene = Long(rows[0])
    files,records,signals = [],[],[]
    for row in rows:
        r = scene.render(row,dest.parent/'clips')
        files.append(r)
        t,im,precise = decode(dest.parent/'clips'/(r['key']+'.mp4'))
        assert len(t)==min(max(r['counts'].values()),40*r['fps'])
        assert np.max(abs(t-np.arange(len(t))/r['fps']))<.001
        for label,n in r['counts'].items():
            if n<=len(t):
                meta,x = observe(t[:n],im[:n],precise[:n])
            else:
                meta,x = dict(reason='límite 40 s'),None
            records.append(dict(key=r['key'],group=seed,kind=r['kind'],label=label,slot=r['slot'],count=n,
                                T=r['T'] or 0.,rest=r['t99'] or 0.,start=r['start'],duration=(n-1)/r['fps']-r['start'],
                                mixed=r['mixed'],common=r['common'],fingers=r['n'],neighbor=r['neighbor'],
                                intense=r['intense'],glove=r['glove'],**meta))
            if x is not None:
                signals.append(x)
        del im,precise
    with dest.with_suffix('.part').open('wb') as f:
        np.savez(f,scenes=json.dumps(files,allow_nan=False),records=json.dumps(records,allow_nan=False),
                 matrices=np.stack(signals) if signals else np.empty((0,len(AXIS),265),'f'))
    dest.with_suffix('.part').replace(dest)


def hands(bank,wait=False):
    for seed in seeds(bank):
        path = ROOT/bank/f'{seed}.npz'
        if wait:
            start = time.monotonic()
            while not path.exists():
                if time.monotonic()-start>1200:
                    raise TimeoutError(path)
                time.sleep(2.)
        with np.load(path) as data:
            yield json.loads(str(data['scenes'])),json.loads(str(data['records'])),data['matrices']


def stream(bank,wait=False):
    for _,rows,x in hands(bank,wait):
        it = iter(x)
        for r in rows:
            yield r,next(it) if not r['reason'] else None
        assert next(it,None) is None


if __name__=='__main__':
    with ProcessPoolExecutor(int(os.getenv('NCPU','9'))) as pool:
        for b in sys.argv[1:]:
            (ROOT/b/'clips').mkdir(parents=True,exist_ok=True)
            start = time.monotonic()
            for i,_ in enumerate(pool.map(one,[(b,s) for s in seeds(b)]),1):
                if i%8==0:
                    print(b,i,round(time.monotonic()-start,1),flush=True)
