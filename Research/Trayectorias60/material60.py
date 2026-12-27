"""Diagnóstico geométrico retrospectivo. El simulador solo entra después de predecir."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import os,json
import numpy as np
from banco60 import pool_init,HERE,save
from estres60 import inputs,FOLDER,absolute
from zonas60 import inputs as mesh
from candidato60 import prev
from soporte60 import geometry,independent,combine
from elegido60 import tag

def source_position(p,ts,mat,r,move):
    # Recuperar las coordenadas del tejido de procedencia. El mapeo
    # de remap va del píxel observado a su origen, sin invertirlo por tanteo.
    q = p.copy().astype(float)
    if move:
        rng = np.random.default_rng([60631,r['seed']])
        amp,direction,speed = rng.uniform(1.8,3.4),rng.uniform(0.,np.pi),rng.uniform(.6,1.3)
        cs,sn = np.cos(direction),np.sin(direction)
        xy = (mat@np.r_[r['axis_xy'],1.])[:,:2]
        u,v = (p-xy[:,None,:]).transpose(2,0,1)
        mag = amp*(1.-np.exp(-5.*ts))*(np.exp(-.6*ts)+.44*np.sin(3.4*speed*ts))
        mag[ts<=0.] = 0.
        mag = mag[:,None]*np.exp(-(u*u+v*v)/195.)
        a,b = (cs*u+sn*v)/9.,(cs*v-sn*u)/9.
        q += mag[:,:,None]*np.stack([.7*a+.5*b,.5*a-.7*b],axis=2)
    inv = np.linalg.inv(mat)
    return q@inv[:,:2,:2].transpose(0,2,1)+inv[:,None,:2,2]

def one(job):
    k,r,move,item = job
    pred = item['predictions']['60']['value']
    if not (pred or {}).get('via60'):
        return
    src = FOLDER/(r['key']+('-elastico' if move else '-fijo')+'.mp4')
    assert sha256(src.read_bytes()).hexdigest()==item['sha256']
    t,im,raw = prev.decode(src)
    z = prev.read(t,im,raw,prev.initial_frame(src))
    frames,p,j,_,_,stamps = mesh(t,raw,z,pred['at'])
    a,b = geometry(frames,p,z['m']['radius'],j)
    u,v = independent(frames,p,z['m']['radius'],j)
    d,quality = combine(a,b,u,v)
    a[quality<=.14] = 0.
    ts = np.round((stamps-r['start'])*r['fps'])/r['fps']
    mat = np.stack([absolute(r,s) for s in ts])
    def source(q):
        return source_position(q,ts,mat,r,move)
    target = source(p)[j]
    ok = np.arange(len(ts))!=j
    def err(q):
        return np.linalg.norm(source(q)-target,axis=2)[ok]
    base,cont,local = err(p),err(p+a),err(p+d)
    return dict(hand=r['seed'],key=r['key'],reflejo=r['spec'],muestras=base.size,
       inicial=base.mean(),contorno=cont.mean(),zonas=local.mean(),
       mejora=(local.mean()<cont.mean()),error=item['predictions']['60']['error'],
       acierto=item['predictions']['60']['hit'],retirada=abs(r['start']-pred['onset']))

def summarize(rows):
    def part(seq):
        if not seq:
            return dict(n=0)
        return dict(n=len(seq),manos=len(set(r['hand'] for r in seq)),
                posiciones=sum(int(r['muestras']) for r in seq),
                **{f:float(np.mean([r[f] for r in seq])) for f in
                   ('inicial','contorno','zonas','mejora','error','acierto','retirada')})
    return dict(total=part(rows),brillo=part([r for r in rows if r['reflejo']]),
                mate=part([r for r in rows if not r['reflejo']]))

def run():
    jobs = []
    for k,r in inputs():
        parts = [json.loads((FOLDER/(r['key']+'-'+s+'.json')).read_text()) for s in ('fijo','elastico')]
        if all(u['predictions']['60']['ok'] for u in parts):
            for move,item in enumerate(parts):
                jobs.append((k,r,bool(move),item))
    assert len(jobs)==150
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        a = list(pool.map(one,jobs,chunksize=2))
    pairs = [(u,v) for u,v in zip(a[::2],a[1::2],strict=True) if u and v]
    assert all(u['key']==v['key'] for u,v in pairs)
    out = dict(sello=tag(),comunes=len(jobs)//2,
               fijo=summarize([u for u,v in pairs]),elastico=summarize([v for u,v in pairs]))
    save(HERE/'datos/Material.json',out)
    print(out['fijo']['total'],out['elastico']['total'])

if __name__=='__main__':
    run()
