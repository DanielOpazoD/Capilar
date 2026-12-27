"""Manos disjuntas, MP4 de 10 s tras la retirada y etiquetas solo en el generador."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json,os,sys,time
import numpy as np
from banco61 import sim,pool_init,field,visit,decide
from pixeles61 import observe,CLOCK
from relieve62 import Tissue,pose
from resolver61 import seal as seal61
from elegido60 import tag

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'build/r62'
SETS=dict(ensayo=(1810001,4),entrena=(1811001,100),ajuste=(1812001,80),control=(1813001,200),
           examen=(1814001,96),estres=(1815001,80),replica=(1816001,96))
TEST=('examen','estres','replica')

def schedule(name,s):
    rng=np.random.default_rng([6209,s])
    if name=='control':
        yield 'detenido',None,float(rng.uniform(3.,9.85)),float(rng.uniform(.1005,.14))
        yield 'parcial',None,float(rng.uniform(1.5,6.9)),float(rng.uniform(.101,.18))
        return
    goals=rng.uniform([1.,3.,4.5,6.,7.,8.,9.,6.],[3.,4.5,6.,7.,8.,9.,9.50,9.45])
    for i,y in enumerate(goals):
        mode=['simple','doble','pausa','simple'][(s//4+i)%4]
        yield mode,float(y),float(y),.11
    yield 'nulo',None,2.,.11
    yield 'parcial',None,float(rng.uniform(1.4,4.5)),float(rng.uniform(.104,.165))
    yield 'detenido',None,float(rng.uniform(4.5,9.75)),.105 if name=='estres' else .11
    yield 'activo',None,float(rng.uniform(10.1,13.5)),.11

def setup(name,seed):
    with patch.dict(sim.prev.old.BANK,banco62=(ROOT/name,range(seed,seed+1))):
        sample=list(sim.series('banco62',seed))[2+seed%2]
    rng=np.random.default_rng([627,seed])
    stress=name=='estres'
    dynamic=stress or seed%4<2
    shine=stress or seed%2==1
    hand,_,spot,axis=sim.geometry(sample,0.)
    cfg=dict(sample,delay54=float(rng.uniform(.10,.72)),direction=float(rng.uniform(-np.pi,np.pi)),
        tau54=2.,shape54=1.,wave=True,spot_xy=spot.tolist(),axis_xy=axis.tolist(),
        power61=float(rng.uniform(.76,1.97)),tilt=float(rng.uniform(6.5,12.) if stress else rng.uniform(2.,8.)) if dynamic else 0.,
        depth62=float(rng.uniform(.12,.84)) if dynamic else 0.,phi62=float(rng.uniform(-np.pi,np.pi)),
        focus62=int(rng.integers(14,65)),span62=float(rng.uniform(.7,2.3)),
        shine62=float(rng.uniform(.08,.40) if stress else rng.uniform(.025,.23)) if shine else 0.,
        peak62=float(rng.uniform(7.1,9.6) if stress else rng.uniform(2.,9.)),spec=shine)
    if stress:cfg.update(crf=int(rng.choice([23,27])),sweep=float(rng.uniform(.12,.34)),peak=cfg['peak62'])
    if name=='replica':cfg.update(crf=int(rng.choice([15,19,24])),knee=float(rng.uniform(.02,.58)))
    return cfg,hand

def render(folder,hand,c):
    cam=Tissue(c,hand)
    truth=[]
    def target(h,r,t):
        val=field(h,r,t)
        truth.extend([t,val[3]])
        return val
    with patch.object(sim,'fields',target):
        record=sim.render(hand,c,folder,cam)
    assert cam.n==10*c['fps']
    return record,cam,truth

def make(job):
    name,seed,h=job
    folder=ROOT/name
    dst=folder/(str(seed)+'.json')
    if dst.is_file():
        assert json.loads(dst.read_text())['seal']==h
        return
    cfg,hand=setup(name,seed)
    rows=[];clips=[]
    for j,(kind,goal,v,limit) in enumerate(schedule(name,seed)):
        key=sha256(f'62/{seed}/{j}'.encode()).hexdigest()[:24]
        c=dict(cfg,key=key,law61=kind,goal=goal,virtual=v,limit61=limit)
        record,cam,truth=render(folder/'clips',hand,c)
        path=folder/'clips'/(key+'.mp4')
        row=dict(seed=seed,key=key,sha=record['sha256'],kind=kind,T=goal,start=c['start'],spec=bool(c['spec']),
                 glove=bool(hand.glove),fps=c['fps'],crf=c['crf'],dynamic=bool(c['tilt']),bound=limit)
        if name not in ('entrena','control'):
            e,d=decide(*visit(path),'60')
            row.update(base={k:float(e[k]) for k in ('onset','at','t90')} if e else None,why=d['why'])
        obs,row['reason']=observe(path)
        if obs:
            row.update(onset=obs['onset'],at=obs['at'])
            t=obs['onset']+CLOCK-c['start']
            coords=np.arange(cam.n+1)/c['fps']
            y=np.column_stack((np.interp(t,*truth),pose(c,t),
               np.interp(t,coords,cam.shine),np.interp(t,coords,cam.drift)))
            assert y.shape==(64,6) and np.isfinite(y).all()
            clips.append(dict(x=obs['x'],q=obs['q'],rest=obs['rest'],support=obs['support'],index=j,
                     y=goal or -1.,aux=y.astype('f')))
        rows.append(row)
    if clips:
        np.savez(folder/f'{seed}.npz',**{k:np.stack([c[k] for c in clips]) for k in clips[0]})
    dst.write_text(json.dumps(dict(seal=h,rows=rows)))

def pack(name):
    first,n=SETS[name]
    arrays=[];rows=[]
    for s in range(first,first+n):
        v=json.loads((ROOT/name/f'{s}.json').read_text())['rows']
        if any(r['reason']=='ok' for r in v):
            with np.load(ROOT/name/f'{s}.npz',allow_pickle=False) as a:
                u=dict(a)
                u['index']+=len(rows)
                arrays.append(u)
        rows.extend(v)
    z={k:np.concatenate([a[k] for a in arrays]) for k in arrays[0]}
    z['y']=z['y'].astype('f')
    assert len(set(r['sha'] for r in rows))==len(rows)
    assert np.array_equal(z['index'],[i for i,r in enumerate(rows) if r['reason']=='ok'])
    np.savez_compressed(ROOT/(name+'.npz'),**z)
    (ROOT/(name+'.json')).write_text(json.dumps(rows))
    print('empaquetado',name,len(rows),len(z['index']),flush=True)

if __name__=='__main__':
    start=time.monotonic()
    code=sha256(Path(__file__).read_bytes()+(HERE/'relieve62.py').read_bytes()+tag().encode()+seal61().encode()).hexdigest()
    with ProcessPoolExecutor(int(os.getenv('NCPU','14')),initializer=pool_init) as p:
        for name in sys.argv[1:]:
            (ROOT/name/'clips').mkdir(exist_ok=True,parents=True)
            a,n=SETS[name]
            for i,_ in enumerate(p.map(make,[(name,s,code) for s in range(a,a+n)]),1):
                if i%4==0:print(name,i,round(time.monotonic()-start,1),flush=True)
            pack(name)
