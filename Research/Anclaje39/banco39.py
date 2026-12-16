"""Bancos sintéticos sin reloj del final compartido. Cada escena se codifica solo una vez."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import sys
import time
import numpy as np
from scipy.optimize import brentq
import torch
from banco38 import Long,curve,prior
from prefijos39 import ROOT
from extraer39 import OLD

BANKS = {'formar':(1110001,480),'riesgo':(1120001,96),
         'prueba':(1130001,240),'borde':(1140001,120)}
MARGINS = (1.,3.,4.5)


def seeds(bank):
    start,count = BANKS[bank]
    return range(start,start+count)


def spec(bank,seed):
    assert seed in seeds(bank)
    j = seed-BANKS[bank][0]
    g = np.random.default_rng([39161,seed])
    u = g.uniform
    test = bank in ('prueba','borde')
    b = next(prior(seed,'examen' if test else 'forma'))
    hard = bool(g.random()<.27 or bank in ('riesgo','borde'))
    if hard:
        b.update(sweep=u(.12,.40),peak=u(.1,4.),tint=u(.8,1.2,3).tolist())
    elif j%7==0:
        b.update(sweep=0.,spot=0.)
    if bank=='formar':
        b.update(width=int(g.choice([108,144],p=[.70,.30])),fps=int(g.choice([20,24])))
    b['spot'] *= 1.5
    fps = b['fps']
    start = round(u(3.25,5.45)*fps)/fps
    length = int(u(30.,39.)*fps)/fps if bank=='formar' else (40*fps-1)/fps
    if bank=='formar':
        times = [u(1.,10.) if j%4==0 else u(8.,19.)]
    elif bank=='prueba':
        lo = 10.+2*(j%4)
        times = [u(lo+.001,lo+1.999)]
        if j%8 in (0,1,6,7):
            times.append(u(8.01,9.99) if j%8 in (0,6) else u(.9,7.99))
    else:
        times = [u(18.,26.)]
    for slot,t in enumerate(times):
        knot,pivot = u(3.4,5.6),u(9.,16.)
        mixed = bool(g.random() < (.44 if test else .33))
        common = bool(not mixed and g.random()<.36 and .58<(t-knot)/(pivot-knot)<1.61)
        r = dict(b,seed=seed,start=start,length=length-start+1./fps,slot=slot,T=t,
                 shape=u(.71,1.85) if g.random()<.87 else 0.,common=common,mixed=mixed,
                 knot=knot,pivot=pivot,fast=u(1.45,2.10) if test else u(1.28,1.91),
                 slow=u(.61,1.04) if test else u(.74,1.16),fraction=u(.18,.78),
                 kind='positivo',intense=hard,neighbor=bool(g.integers(2) or bank in ('riesgo','borde')),
                 floor=u(.115,.31),tempo=u(4.,11.),noise=390000000+seed*2+slot,replica=False)
        kinds = ['positivo']
        if bank=='formar' and j%3==0:
            kinds.append('incompleto')
        if bank=='prueba' and slot==0:
            kinds.append('control')
        if bank in ('riesgo','borde'):
            kinds = ['lento','incompleto','control']
        rest = brentq(lambda s:float(curve(s,r))-.01,t,180.)
        for kind in kinds:
            key = sha256(f'cap39/{bank}/{seed}/{slot}/{kind}'.encode()).hexdigest()[:24]
            positive = kind in ('positivo','lento')
            row = dict(r,key=key,kind=kind,T=t if positive else None,rest=rest if positive else None)
            y = curve(np.linspace(0.,40.,401),row)
            assert np.isfinite(y).all() and np.all(np.diff(y)<=1.e-6)
            if positive:
                assert abs(curve(t,row)-.1)<1.e-7 and abs(curve(rest,row)-.01)<1.e-7
            elif kind=='incompleto':
                assert y.min()>.10
            else:
                assert y.max()==0.
            yield row


def render(job):
    bank,seed = job
    dest = ROOT/bank/f'{seed}.json'
    if dest.exists():
        return
    torch.set_num_threads(1)
    group = list(spec(bank,seed))
    scene = Long(group[0])
    files = [scene.render(r,dest.parent/'clips') for r in group]
    tmp = dest.with_suffix('.part')
    tmp.write_text(json.dumps(files,allow_nan=False))
    tmp.replace(dest)


def frames(bank):
    if bank in ('ajuste','curso'):
        for p in sorted((OLD/bank).glob('*.npz')):
            with np.load(p) as f:
                for r in json.loads(str(f['scenes'])):
                    yield dict(r,rest=r.get('t99'))
    else:
        for i in seeds(bank):
            yield from json.loads((ROOT/bank/f'{i}.json').read_text())


def generate(bank):
    (ROOT/bank/'clips').mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
        start = time.monotonic()
        for i,_ in enumerate(pool.map(render,[(bank,s) for s in seeds(bank)]),1):
            if i%12==0 or i==len(seeds(bank)):
                print(bank,i,round(time.monotonic()-start,2),flush=True)


if __name__=='__main__':
    for bank in sys.argv[1:]:
        generate(bank)
