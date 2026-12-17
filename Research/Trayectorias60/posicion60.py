"""Error respecto a la misma posición material anclada, tras la codificación del MP4."""
from concurrent.futures import ProcessPoolExecutor
import os,sys,json
import numpy as np
from banco51 import transport
from banco60 import HERE,ROOT,files,pool_init,save
from candidato59 import prev
from banco45 import load_track
from zonas60 import inputs
from soporte60 import follow
from muestras58 import extract

def absolute(r,t):
    if t<=0.:
        return np.eye(3)
    w = r['width']
    scale = w/90.
    change = np.array([[scale,0.,.5*scale-.5],[0.,scale,.5*scale-.5],[0.,0.,1.]])
    # CameraMotion se llama una vez por fotograma posterior a la retirada.
    m = np.vstack([transport(r,t),[0.,0.,1.]])
    return np.linalg.inv(change)@m@change

def score(job):
    folder,r,cut = job
    path,p = files(folder,r)
    z = load_track(p)
    if cut is None:
        x = extract(z,None)
        if not x:
            return
        cut = x[-1][1]
    t,_,raw = prev.decode(path)
    frames,pos,j,ids,times,stamps = inputs(t,raw,z,cut)
    shift,q = follow(frames,pos,z['m']['radius'],j)
    ts = np.round((stamps-r['start'])*r['fps'])/r['fps']
    tr = np.stack([absolute(r,a) for a in ts])
    ref = np.c_[pos[j],np.ones(25)]@np.linalg.inv(tr[j]).T
    truth = (ref@tr.transpose(0,2,1))[...,:2]
    assert np.max(abs(pos[j]-truth[j]))<.0001
    # Error de posición, excluida el ancla cuya posición inicial no está en evaluación.
    use = np.arange(len(ts))!=j
    err = lambda p:np.linalg.norm(p[use]-truth[use],axis=2)
    a,b = err(pos),err(pos+shift)
    return dict(seed=r['seed'],key=r['key'],brillo=r['spec'],rotacion=r['rotation'],
                global_px=a.mean(),local_px=b.mean(),alto_global=(a>1.5).mean(),alto_local=(b>1.5).mean(),
                confiable=(q[use]>.60).mean(),zonas=a.size,peor=b.mean()>a.mean())

def report(obs):
    a = {}
    for key,cond in [('todos',lambda r:True),('giro',lambda r:r['rotacion']),('traslacion',lambda r:not r['rotacion']),
                    ('brillo',lambda r:r['brillo']),('sin_brillo',lambda r:not r['brillo'])]:
        z = [r for r in obs if cond(r)]
        if z:
            a[key] = dict(n=len(z),manos=len(set(r['seed'] for r in z)),posiciones=sum(r['zonas'] for r in z),
                **{v:float(np.mean([r[v] for r in z])) for v in ('global_px','local_px','alto_global','alto_local','confiable','peor')})
    return a

def main(lateral):
    pool_init()
    if lateral:
        from espacial59 import FOLDER,data
        jobs = [(FOLDER,r,None) for r in data()]
    else:
        from examen60 import main,results,sealed
        seal = sealed()
        jobs = [(main.BANK[k][0],r,r['pack']['at']) for k in ('examen','luz','doble','final')
                for r in results(ROOT,k,seal) if r.get('pack')]
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as pool:
        obs = [v for v in pool.map(score,jobs,chunksize=3) if v]
    out = report(obs)
    print(len(jobs),len(obs),out)
    save(HERE/'datos/Historia-soporte.json' if lateral else HERE/'datos/Registro.json',dict(candidatos=len(jobs),resumen=out))

if __name__=='__main__':
    main('lateral' in sys.argv)
