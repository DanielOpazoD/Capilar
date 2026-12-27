"""MP4 disjuntos por mano. El lote de entrenamiento se guarda en fragmentos para transmisión incremental."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import json,os,sys,time
import numpy as np
from banco62 import setup,schedule,render,pool_init,decide,visit
from campo63 import read
from oraculo63 import labels

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'build/r63'
SETS={'piloto':(1900001,4),**{f'curso{i}':(1901001+i*40,40) for i in range(8)},
      'ajuste':(1902001,84),'limites':(1903001,240),
      'brillo':(1904001,72),'giro':(1905001,56),'usual':(1906001,64)}
TEST=('brillo','giro','usual')

def design(name,seed):
    cfg,h=setup('replica',seed)
    rng=np.random.default_rng([6301,seed])
    stress=name=='giro'
    intense=stress or name=='brillo' or (name!='usual' and seed%5!=0)
    moving=stress or seed%4!=0
    if name=='usual':intense=False
    cfg.update(tilt=float(rng.uniform(6.,13.) if stress else rng.uniform(3.5,10.)) if moving else 0.,
         depth62=float(rng.uniform(.18,.96)) if moving else 0.,
         shine62=float(rng.uniform(.22,.46) if intense else rng.uniform(.02,.09) if seed%2 else 0.),
         spec=intense,sweep=float(rng.uniform(.12,.34)) if intense else 0.,
         peak62=float(rng.uniform(7.,9.45) if stress else rng.uniform(3.2,9.4)),
         span62=float(rng.uniform(.45,2.1)),focus62=int(rng.integers(15,80)),
         crf=int(rng.choice([23,27] if stress else [14,18,21,24,27] if name!='brillo' else [15,18,21])),
         roll51=float(rng.uniform(2.,7.8)) if moving else 0.,zoom51=float(rng.uniform(.015,.058)) if moving else 0.)
    cfg['peak']=cfg['peak62']+float(rng.uniform(-1.,.5))
    return cfg,h

def cases(name,seed):
    rng=np.random.default_rng([6319,seed])
    if name=='limites':
        yield 'detenido',None,float(rng.uniform(3.2,9.6)),float(rng.uniform(.1001,.118))
        yield 'parcial',None,float(rng.uniform(1.4,6.)),float(rng.uniform(.1005,.17))
        yield 'activo',None,float(rng.uniform(10.01,12.)),.104
        return
    for kind,y,v,bound in schedule('otros',seed):
        if kind=='detenido':
            bound=.105 if name=='giro' else float(rng.uniform(.101,.13))
        yield kind,y,v,bound

def work(arg):
    name,seed,token=arg
    folder=ROOT/name
    dst=folder/f'{seed}.json'
    if dst.exists():
        assert json.loads(dst.read_text())['token']==token
        return seed
    cfg,hand=design(name,seed)
    rows=[];data=[]
    train=name.startswith('curso')
    for j,(kind,goal,v,limit) in enumerate(cases(name,seed)):
        key=sha256(f'63/{seed}/{j}'.encode()).hexdigest()[:24]
        rec=dict(cfg,key=key,law61=kind,goal=goal,virtual=v,limit61=limit)
        meta,cam,truth=render(folder/'clips',hand,rec)
        path=folder/'clips'/(key+'.mp4')
        row=dict(key=key,sha=meta['sha256'],seed=seed,kind=kind,start=rec['start'],T=goal,bound=limit,
          glove=bool(hand.glove),spec=bool(rec['spec']),dynamic=bool(rec['tilt']),crf=rec['crf'],fps=rec['fps'])
        if not train and name!='limites':
            e,d=decide(*visit(path),'60')
            row.update(base={k:float(e[k]) for k in ('onset','at','t90')} if e else None,why=d['why'])
        obs,row['reason']=read(path)
        if obs:
            flow,aux,unit=labels(rec,hand,cam,truth,obs['geom'])
            item={k:obs[k] for k in ('z','zr','x','rest','q','support','visible','qr')}
            data.append(dict(item,index=j,y=goal or -1.,aux=aux,flow=flow,unit=unit))
            row.update(onset=obs['onset'],at=obs['at'])
        rows.append(row)
    if data:np.savez(folder/f'{seed}.npz',**{k:np.stack([v[k] for v in data]) for k in data[0]})
    dst.write_text(json.dumps(dict(token=token,rows=rows)))
    return seed

def pack(name):
    first,n=SETS[name]
    rows=[];arrays=[]
    for seed in range(first,first+n):
        f=ROOT/name/str(seed)
        log=json.loads(f.with_suffix('.json').read_text())['rows']
        if any(r['reason']=='ok' for r in log):
            with np.load(f.with_suffix('.npz'),allow_pickle=False) as data:z=dict(data)
            z['index']+=len(rows)
            arrays.append(z)
        rows.extend(log)
    batch={k:np.concatenate([z[k] for z in arrays]) for k in arrays[0]}
    assert len(set(r['sha'] for r in rows))==len(rows)
    assert np.array_equal(batch['index'],[j for j,r in enumerate(rows) if r['reason']=='ok'])
    assert batch['z'].shape[1:]==(64,32,24,3)
    (ROOT/(name+'.json')).write_text(json.dumps(rows))
    batch['y']=batch['y'].astype('f')
    np.savez(ROOT/(name+'.npz'),**batch)
    if name.startswith('curso'):
        a=batch['flow']
        with (ROOT/(name+'.part')).open('wb') as dest:
            np.savez_compressed(dest,z=batch['z'],y=batch['y'],aux=batch['aux'],
               offset=np.rint(a[...,:2]*32.).clip(-127,127).astype('int8'),
               valid=(a[...,2]>.5).astype('uint8'),highlight=np.rint(a[...,3]*500).clip(0,255).astype('uint8'))
        (ROOT/(name+'.part')).replace(ROOT/(name+'.gpu.npz'))
    print('listo',name,len(rows),len(batch['index']),flush=True)

if __name__=='__main__':
    t=time.monotonic()
    token=sha256(b''.join((HERE/k).read_bytes() for k in ('banco63.py','campo63.py','oraculo63.py'))).hexdigest()
    names=sys.argv[1:];jobs=[]
    for name in names:
        (ROOT/name/'clips').mkdir(parents=True,exist_ok=True)
        a,n=SETS[name]
        jobs.extend((name,i,token) for i in range(a,a+n))
    with ProcessPoolExecutor(int(os.getenv('NCPU','15')),initializer=pool_init) as p:
        groups=p.map(work,jobs)
        for name in names:
            for j in range(SETS[name][1]):
                seed=next(groups)
                if (j+1)%10==0:print(name,j+1,round(time.monotonic()-t,1),flush=True)
            pack(name)
