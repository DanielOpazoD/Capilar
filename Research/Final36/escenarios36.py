"""Uso exclusivo del laboratorio. La verdad dicta los cortes, nunca la lectura."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import os
import sys
import time
import numpy as np
from scipy.optimize import brentq
from simular35 import design as prior,Moving
from simular33 import deficit

ROOT=Path(__file__).resolve().parents[2]/'build/r36'
STUDY={'elige':(860001,96),'examen':(870001,160)}
POST=(1.,3.,4.5,5.,7.5,10.)
LABELS=['antes','t90_1','t90_3','independiente']+['t99_'+str(t) for t in POST]


def design(bank,seed):
    test=bank in ('examen','serie')
    g=np.random.default_rng([36026,seed])
    sequential=bank=='serie'
    start,count=(890001,80) if sequential else STUDY[bank]
    assert start<=seed<start+count
    original=next(prior(seed,'examen' if test else 'forma'))
    intense=bool(g.random()<.25)
    if intense:
        original.update(sweep=g.uniform(.12,.40),peak=g.uniform(.1,2.5),tint=g.uniform(.81,1.19,3).tolist())
    # Una duración corta o intermedia y una larga por mano. Alternar estratos.
    j=seed-start
    strata=(j%2,2+(j%2 if sequential else (j//2)%2))
    for n,group in enumerate(strata):
        a,b=[(1.05,2.99),(3.,4.99),(5.,6.99),(7.,10.85)][group]
        t=float(g.uniform(a,b))
        fixed=float(g.uniform(3.25,17.25))
        r=dict(original,T=t,common=bool(group==3 and g.random()<.55),
               neighbor=bool(g.integers(2)),kind='positivo',intense=intense,
               slot=n,stratum=group,replica=False,noise=360000000+seed*2+n)
        # Las curvas con nudo necesitan una pendiente positiva en todo el intervalo.
        if r['common'] and not (.50< (t-r['knot'])/(r['pivot']-r['knot']) <1.75):
            r['common']=False
        t99=brentq(lambda sec:float(deficit(sec,r))-.01,t,60.)
        ends=[t-.5,t+1,t+3,fixed,*[t99+dt for dt in POST]]
        stops={k:int(np.floor(u*r['fps']+1.e-7)) for k,u in zip(LABELS,ends,strict=True)}
        maximum=int((40.-r['start'])*r['fps']+1.e-6)
        size=min(max(stops.values()),maximum)+1
        r.update(t99=t99,stops=stops,length=size/r['fps'])
        # La segunda pareja añade presión óptica, en idéntica medida con y sin recuperación.
        if n:
            r['spot']*=1.6
        if not intense and (j+2*n)%7==0:
            r.update(spot=0.,sweep=0.)
        for ctrl in (False,True):
            tag=sha256(f'capilar36/{bank}/{seed}/{n}/{ctrl}'.encode()).hexdigest()[:24]
            yield dict(r,key=tag,kind='control' if ctrl else 'positivo',
                       T=None if ctrl else t,t99=None if ctrl else t99)


def create(args):
    bank,seed=args
    folder=ROOT/bank
    file=folder/f'{seed}.json'
    if file.exists():
        return
    rows=list(design(bank,seed))
    scene=Moving(rows[0])
    items=[scene.render(r,folder/'clips') for r in rows]
    file.with_suffix('.part').write_text(json.dumps(items,allow_nan=False))
    file.with_suffix('.part').replace(file)


def seeds(bank):
    start,count=STUDY[bank]
    return range(start,start+count)


def load(bank,seed):
    data=json.loads((ROOT/bank/f'{seed}.json').read_text())
    assert [r['key'] for r in data]==[r['key'] for r in design(bank,seed)]
    return data


if __name__=='__main__':
    for bank in sys.argv[1:]:
        (ROOT/bank/'clips').mkdir(exist_ok=True,parents=True)
        at=time.monotonic()
        with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
            for i,_ in enumerate(pool.map(create,[(bank,s) for s in seeds(bank)]),1):
                if i%8==0:
                    print(bank,i,round(time.monotonic()-at,2),flush=True)
