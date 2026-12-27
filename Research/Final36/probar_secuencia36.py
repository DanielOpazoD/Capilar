"""Prueba prospectiva simulada con duración de archivo fija e idéntica para todas las manos."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from hashlib import sha256
import json
import os
import time
import numpy as np
import torch
from escenarios36 import design,Moving,ROOT
from secuencia36 import read
from datos33 import save

SEEDS=range(890001,890081)


def cases(seed):
    # Solo se reutiliza el diseño de examen, con familias disjuntas.
    idx=seed-SEEDS.start
    group=idx%4
    rows=design('serie',seed)
    for r in rows:
        if r['slot']==int(group>=2):
            assert r['stratum']==group
            yield dict(r,length=35.-r['start'])


def worker(seed):
    torch.set_num_threads(1)
    dest=ROOT/'serie'
    path=dest/f'{seed}.json'
    if path.exists():
        return
    rows=list(cases(seed))
    scene=Moving(rows[0])
    items=[]
    for r in rows:
        data=scene.render(r,dest/'clips')
        clip=dest/'clips'/(r['key']+'.mp4')
        result=read(clip)
        info=dict(seed=seed,key=r['key'],digest=data['sha256'],group=r['stratum'],T=r['T'],
                  T99=r['t99'],start=r['start'],**result)
        if r['T'] and 't90_s' in result:
            end=result['instante_video_s']-r['start']
            info.update(delay90=end-r['T'],delay99=end-r['t99'],error=abs(result['t90_s']-r['T']))
        items.append(info)
    path.with_suffix('.part').write_text(json.dumps(items,allow_nan=False))
    path.with_suffix('.part').replace(path)


def summarize():
    a=[r for s in SEEDS for r in json.loads((ROOT/'serie'/f'{s}.json').read_text())]
    assert len({r['digest'] for r in a})==len(a)==160
    for r in a:
        path=ROOT/'serie/clips'/(r['key']+'.mp4')
        assert sha256(path.read_bytes()).hexdigest()==r['digest']
    pos=[r for r in a if r['T']]
    neg=[r for r in a if not r['T']]
    groups=Counter(r['group'] for r in pos)
    assert list(sorted(groups.values()))==[20]*4
    read=[r for r in pos if 'delay90' in r]
    def stats(part):
        return dict(n=len(part),hits=sum(r['error']<.5 for r in part),
                    mae=float(np.mean([r['error'] for r in part])) if part else None)
    out=dict(n=len(pos),controls=len(neg),false=sum('t90_s' in r for r in neg),
             result=stats(read),noRead=len(pos)-len(read),early=stats([r for r in read if r['delay90']<0]),
             before99=stats([r for r in read if r['delay90']>=0>r['delay99']]),
             under5=stats([r for r in read if 0<=r['delay99']<5]),
             by5=stats([r for r in read if r['delay90']>=0 and r['delay99']<5]),
             by5from90=stats([r for r in read if 0<=r['delay90']<5]),
             fiveToTen=stats([r for r in read if 5<=r['delay99']<=10]),
             later=stats([r for r in read if r['delay99']>10]),
             groups=[stats([r for r in read if r['group']==j]) for j in range(4)])
    save(ROOT/'secuencia.json',out)
    (ROOT/'secuencia.jsonl').write_text(''.join(json.dumps(r,allow_nan=False)+'\n' for r in a))
    print(out)


if __name__=='__main__':
    (ROOT/'serie/clips').mkdir(exist_ok=True,parents=True)
    start=time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
        for i,_ in enumerate(pool.map(worker,SEEDS),1):
            if i%8==0:
                print(i,round(time.monotonic()-start,1),flush=True)
    summarize()
