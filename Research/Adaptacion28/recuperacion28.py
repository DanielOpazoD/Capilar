"""Banco final con controles de perturbación y señales sin destello."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import sys
import numpy as np
import banco28,destellos28,replica28,observar26

NAME='limpieza'
CONFIG=(28501,180,8)
TAGS=('AA','AB','BA','BB','AA_n','AB_n','continuo','limpio')


def register():
    destellos28.SETS[NAME]=CONFIG
    destellos28.register()


def design():
    register()
    seed,n,_=CONFIG
    rng=np.random.default_rng(seed+7)
    for r in destellos28.design(NAME):
        if r['variant']=='AA':
            echo=bool(rng.integers(2))
            skew=float(rng.uniform(.80,2.35))
            width=float(rng.uniform(.175,.73))
            peak=float(rng.uniform(.025,.110))
        r=dict(r,echo=echo,skew=skew,width=width,peak=peak)
        yield r
        if r['variant']=='AB_n':
            for j,tag in enumerate(['continuo','limpio'],4):
                key=sha256(f'calma/{seed}/{r["group"]}/{tag}'.encode()).hexdigest()[:20]
                yield dict(r,key=key,variant=tag,control=False,noiseSeed=seed*100000+r['group']*10+j,
                           gloss=None if tag=='limpio' else r['gloss'])


def envelope(t,r):
    if r['variant'] in ('continuo','limpio'):
        return destellos28.ORIGINAL(t,dict(r,variant='AA' if r['variant']=='continuo' else '00'))
    return destellos28.envelope(t,r)


def render(job):
    banco28.envelope=envelope
    try:
        return banco28.render(job)
    finally:
        banco28.envelope=destellos28.ORIGINAL


def make(h):
    folder=h/NAME/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design():
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(8) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for group in pool.map(render,((folder,g) for g in jobs.values())):
            for r in group:
                print(json.dumps(r),file=f,flush=True)
    print(NAME,len(jobs),flush=True)


if __name__=='__main__':
    h,z=map(Path,sys.argv[1:3])
    register()
    if sys.argv[3]=='video':
        make(h)
    elif sys.argv[3] in ('cache','seguir'):
        observar26.collect(h,z.parent/'r24',NAME,CONFIG[1]*CONFIG[2],sys.argv[3]=='seguir')
    elif sys.argv[3]=='leer':
        replica28.prepare(h,z,NAME)
    else:
        raise ValueError('Operación desconocida')
