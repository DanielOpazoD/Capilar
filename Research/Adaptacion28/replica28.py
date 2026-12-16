"""Series nuevas para comprobar la política de respaldo sin reutilizar exámenes."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
import banco28,escenas27,observar26

EXTRA={'recalibrar':(28301,144,6),'contraste28':(28311,240,8),'habitual':(28321,144,7)}
FRESH=('contraste28','habitual')


def register():
    import datos28
    banco28.SETS.update(EXTRA)
    datos28.TOTAL.update({s:n*m for s,(_,n,m) in EXTRA.items()})


def design(s):
    seed,n,m=EXTRA[s]
    banco28.SETS[s]=EXTRA[s]
    rng=np.random.default_rng(seed+3)
    shifted=np.arange(n)%2==0
    rng.shuffle(shifted)
    same=np.arange(n)%4==0
    rng.shuffle(same)
    # Si la luz es independiente del pulpejo, también se sortea su forma.
    for r in banco28.design(s):
        tag=r['variant']
        if tag=='AA':
            i=r['group']
            a=float(rng.uniform(.88,7.45))
            b=float(rng.uniform(.88,7.45))
            shape=float(rng.uniform(.67,1.91))
            if same[i]:
                a,shape=r['cfg']['t90'],r['cfg']['shape']
            if i%3==1:
                b=float(rng.uniform(5.6,7.48) if a<4.2 else rng.uniform(.86,2.25))
        if s=='recalibrar' and r['control']:
            continue
        yield dict(r,lightA=a,lightB=b,lightShape=shape,matched=bool(same[i]),shifted=bool(shifted[i]),
                   gloss=None if tag=='00' else a if tag[0]=='A' else b)


def make(h,s):
    if s=='habitual':
        escenas27.SETS[s]=EXTRA[s]
        escenas27.make(h,s)
        return
    folder=h/s/'clips'
    folder.mkdir(parents=True,exist_ok=False)
    jobs={}
    for r in design(s):
        jobs.setdefault(r['group'],[]).append(r)
    with ProcessPoolExecutor(9) as pool,(folder.parent/'truth.jsonl').open('x') as f:
        for rows in pool.map(banco28.render,((folder,g) for g in jobs.values())):
            for r in rows:
                print(json.dumps(r),file=f,flush=True)
    print(s,len(jobs),flush=True)


def prepare(h,z,s):
    from lectores28 import run
    import transferir28,iluminacion28,fuente27,puntuar28
    register()
    run(h,z,s)
    transferir28.extract(h,h,s)
    iluminacion28.extract(h,h,s)
    fuente27.run(h,s)
    puntuar28.run(h,z,s)
    puntuar28.infer(h,z,s)


if __name__=='__main__':
    h,z=map(Path,sys.argv[1:3])
    for s in sys.argv[4:]:
        _,n,m=EXTRA[s]
        if sys.argv[3]=='video':
            make(h,s)
        elif sys.argv[3] in ('seguir','cache'):
            observar26.collect(h,z.parent/'r24',s,n*m,sys.argv[3]=='seguir')
        elif sys.argv[3]=='leer':
            prepare(h,z,s)
        else:
            raise ValueError('Operación no reconocida')
