"""Comprobación adicional, sin cambiar la política. Forzar el destello sobre el cruce rápido."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json,os
import numpy as np
from banco63 import ROOT,SETS,design,render,read,labels,visit,decide,pack,pool_init

SETS['coincide']=(1909001,48)

def run(seed):
    cfg,hand=design('brillo',seed)
    rng=np.random.default_rng([63891,seed])
    goal=float(rng.uniform(1.3,3.7))
    cfg.update(peak=goal,peak62=goal,span62=.65,light_seconds=.68,
               radius=7.,extent=2.,shift=0.,sweep=float(rng.uniform(.18,.32)))
    kind=['simple','doble','pausa'][seed%3]
    folder=ROOT/'coincide'
    rows=[];data=[]
    for j,view in enumerate(['sin barrido','en el cruce','sin cruce']):
        key=sha256(f'63/{seed}/{j}'.encode()).hexdigest()[:24]
        c=dict(cfg,key=key,law61=kind,goal=goal,virtual=goal,limit61=.105)
        if not j:c.update(shine62=0.,sweep=0.)
        if j==2:c.update(law61='detenido' if seed%2 else 'parcial',goal=None)
        meta,cam,truth=render(folder/'clips',hand,c)
        path=folder/'clips'/(key+'.mp4')
        e,info=decide(*visit(path),'60')
        row=dict(key=key,sha=meta['sha256'],seed=seed,kind=c['law61'],view=view,start=c['start'],T=c['goal'],
            glove=bool(hand.glove),spec=bool(j),dynamic=bool(c['tilt']),crf=c['crf'],fps=c['fps'],why=info['why'],
            base={k:float(e[k]) for k in ('onset','at','t90')} if e else None)
        obs,row['reason']=read(path)
        if obs:
            f,a,unit=labels(c,hand,cam,truth,obs['geom'])
            ds={k:obs[k] for k in ('z','zr','x','rest','q','support','visible','qr')}
            data.append(dict(ds,index=j,y=c['goal'] or -1.,aux=a,flow=f,unit=unit))
            row.update(onset=obs['onset'],at=obs['at'])
        rows.append(row)
    if data:np.savez(folder/f'{seed}.npz',**{k:np.stack([v[k] for v in data]) for k in data[0]})
    (folder/f'{seed}.json').write_text(json.dumps(dict(rows=rows)))

if __name__=='__main__':
    from ajustar63 import verify,STAGES
    from inferir63 import cache,torch
    verify()
    first,n=SETS['coincide']
    (ROOT/'coincide/clips').mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(int(os.getenv('NCPU','5')),initializer=pool_init) as pool:
        for i,_ in enumerate(pool.map(run,range(first,first+n))):
            if i%8==7:print(i+1,flush=True)
    pack('coincide')
    torch.set_num_threads(2)
    for stage in ('legacy',*STAGES):cache('coincide',stage)
