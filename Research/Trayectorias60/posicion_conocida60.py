"""Intervención diagnóstica sobre posiciones. Prohibida para inferencia y para elegir el motor."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
from hashlib import sha256
import os,json
import numpy as np
from banco60 import files,HERE,ROOT,pool_init,save
from examen60 import main,results,sealed
from elegido60 import tag
from candidato60 import visit,decide,compute,prev
from estres60 import inputs,absolute,FOLDER
from material60 import source_position
from zonas60 import inputs as mesh
import soporte60 as tracking

def ideal(prior,anchor,stamps,r,deform):
    times=np.round((stamps-r['start'])*r['fps'])/r['fps']
    mat=np.stack([absolute(r,s) for s in times])
    def source(p):
        return source_position(p,times,mat,r,deform)
    target=source(prior)[anchor]
    q=target@mat[:,:2,:2].transpose(0,2,1)+mat[:,None,:2,2]
    if deform:
        for _ in range(20):
            residual=target-source(q)
            if np.max(abs(residual))<1.e-6:
                break
            q+=residual@mat[:,:2,:2].transpose(0,2,1)
    assert np.max(abs(source(q)-target))<1.e-5 and np.max(abs(q[anchor]-prior[anchor]))<1.e-5
    return q-prior

def one(job):
    part,k,r,item=job
    if part=='examen':
        path=files(ROOT/k,r)[0]
        args=[r[j] for j in ('reader','obs56','obs57','x','w')]
    else:
        path=FOLDER/(r['key']+'-'+part+'.mp4')
        assert sha256(path.read_bytes()).hexdigest()==item['sha256']
        *args,pack=visit(path)
        current,_=decide(*args,pack,'60')
        assert abs(current['t90']-item['predictions']['60']['value']['t90'])<1.e-7
    t,im,raw=prev.decode(path)
    z=prev.read(t,im,raw,prev.initial_frame(path))
    frames,p,j,_,_,stamps=mesh(t,raw,z,args[-1]['at'])
    truth=ideal(p,j,stamps,r,part=='elastico')
    _,q=tracking.follow(frames,p,z['m']['radius'],j)
    truth[q<=.14]=0.
    def known(clip,points,radius,ref):
        assert ref==j and np.array_equal(points,p)
        return truth.astype('f'),q
    # Solo reemplazar la posición de los puntos con apoyo.
    # Permiso, tiempo de decisión, posición en el ancla y calidad quedan fijados.
    with patch.object(tracking,'follow',known):
        alternative=compute(z,(t,im,raw),*args)
    e,_=decide(*args,alternative,'zonas')
    prior=item['predictions']['60']['value']
    assert e['at']==prior['at'] and e['onset']==prior['onset']
    return dict(part=part,key=r['key'],seed=r['seed'],T=r['T'],base=prior['t90'],exacta=e['t90'])

def summary(rows):
    t,a,b=[np.asarray([r[k] for r in rows]) for k in ('T','base','exacta')]
    x,y=abs(t-a),abs(t-b)
    return dict(n=len(t),manos=len(set(r['seed'] for r in rows)),
               mae=[float(x.mean()),float(y.mean())],aciertos=[int((x<.5).sum()),int((y<.5).sum())],
               variacion=float(abs(a-b).mean()),p90=float(np.quantile(abs(a-b),.9)),
               mejora=int(((x>=.5)&(y<.5)).sum()),pierde=int(((x<.5)&(y>=.5)).sum()))

def run():
    h=sealed()
    jobs=[('examen',k,r,r) for k in main.EXAMS for r in results(ROOT,k,h)
        if r['predictions']['59']['ok'] and r.get('pack')]
    assert len(jobs)==483
    for k,r in inputs():
        kinds=('fijo','elastico')
        parts=[json.loads((FOLDER/(r['key']+'-'+s+'.json')).read_text()) for s in kinds]
        if all(u['predictions']['60']['ok'] and u['predictions']['60']['value'].get('via60') for u in parts):
            jobs.extend((s,k,r,u) for s,u in zip(kinds,parts))
    assert len(jobs)==483+148
    out=[]
    with ProcessPoolExecutor(int(os.getenv('NCPU','6')),initializer=pool_init) as pool:
        for i,r in enumerate(pool.map(one,jobs,chunksize=2)):
            out.append(r)
            if i%100==99:
                print(i+1,flush=True)
    report={k:summary([r for r in out if r['part']==k]) for k in ('examen','fijo','elastico')}
    save(HERE/'datos/PosicionConocida.json',dict(sello=tag(),**report))
    print(report)
if __name__=='__main__':
    run()
