"""Nuevas familias para contrastar otra hipótesis tras cerrar el examen principal."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import sys
import time
import numpy as np
from scipy.optimize import brentq
import torch
from banco38 import prior,Long,curve
from banco39 import ROOT,seeds,BANKS
from observar39 import save

GROUPS = {'replica':range(1150001,1150161),'estres':range(1160001,1160061)}


def specs(name,seed):
    assert seed in GROUPS[name]
    j = seed-GROUPS[name].start
    g = np.random.default_rng([39637,seed])
    u = g.uniform
    base = next(prior(seed,'examen'))
    fps = base['fps']
    start = round(u(3.25,5.45)*fps)/fps
    hard = name=='estres' or bool(g.random()<.30)
    if hard:
        base.update(sweep=u(.12,.40),peak=u(.1,4.),tint=u(.8,1.2,3).tolist())
    base['spot'] *= 1.5
    times = [10+2*(j%4)+u(.001,1.999)]
    if name=='estres':
        times = [u(18.,26.)]
    elif j%8 in (0,2,5,7):
        times.append(u(8.01,9.99) if j%8 in (0,5) else u(.9,7.99))
    for slot,t in enumerate(times):
        knot,pivot = u(3.4,5.6),u(9.,16.)
        mixed = bool(g.random()<.45)
        common = bool(not mixed and g.random()<.38 and .58<(t-knot)/(pivot-knot)<1.61)
        r = dict(base,seed=seed,start=start,length=40.-start,slot=slot,T=t,
                 shape=u(.71,1.85) if g.random()<.87 else 0.,common=common,mixed=mixed,
                 knot=knot,pivot=pivot,fast=u(1.45,2.1),slow=u(.61,1.04),fraction=u(.18,.78),
                 kind='positivo',intense=hard,neighbor=bool(g.integers(2) or name=='estres'),
                 floor=u(.115,.31),tempo=u(4.,11.),noise=395000000+seed*2+slot,replica=False)
        kinds = (['lento','control','incompleto'] if name=='estres'
                 else ['positivo','control'] if slot==0 else ['positivo'])
        rest = brentq(lambda s:float(curve(s,r))-.01,t,180.)
        for kind in kinds:
            key = sha256(f'cap39b/{name}/{seed}/{slot}/{kind}'.encode()).hexdigest()[:24]
            pos = kind in ('positivo','lento')
            yield dict(r,key=key,kind=kind,T=t if pos else None,rest=rest if pos else None)


def render(job):
    name,seed = job
    torch.set_num_threads(1)
    dest = ROOT/name/f'{seed}.json'
    if dest.exists():
        return
    group = list(specs(name,seed))
    scene = Long(group[0])
    save(dest,[scene.render(r,dest.parent/'clips') for r in group])


def frames(name):
    for seed in GROUPS[name]:
        yield from json.loads((ROOT/name/f'{seed}.json').read_text())


if __name__=='__main__':
    groups = [set(seeds(k)) for k in BANKS]+[set(v) for v in GROUPS.values()]
    assert sum(map(len,groups))==len(set().union(*groups))
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        for name,g in GROUPS.items():
            (ROOT/name/'clips').mkdir(parents=True,exist_ok=True)
            start = time.monotonic()
            for i,_ in enumerate(pool.map(render,[(name,seed) for seed in g]),1):
                if i%10==0:
                    print(name,i,round(time.monotonic()-start,2),flush=True)
