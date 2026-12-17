"""Aprender la distribución de los próximos cinco segundos, incluido el no cruce."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json,numpy as np
from pathlib import Path
from banco44 import samples,ROOT as BASE44
from banco45 import load_track,ROOT as BASE45
from preparar46 import examples
from banco46 import ROOT
from optica46 import signal,contrasts
from trayectoria46 import paths
from bosque46 import forest

FILE = ROOT/'futuro.npz'

def evidence(s,at,template):
    # Extrapolar la pendiente en varios tramos y medir el error de esa extrapolación.
    # Todas las ventanas se cierran en el último cuadro disponible.
    age = at-s['m']['onset']
    n = np.searchsorted(s['at'],at+1.e-7,'right')
    t = s['at'][:n]-at
    u = contrasts(s['p'][:n])
    x = u[:,:,2]+.45*u[:,:,1]
    amp = -x[-8:].mean(0)
    a = x/np.maximum(.035,amp)
    cols = [[age],template,amp,x[-10:].std(0),s['stat'][n-10:n].std(0)]
    for w in (1.,2.,3.5,5.):
        plane = (t<=-w*.35)&(t>=-w)
        if plane.sum()<3:
            cols.append(np.zeros(18))
            continue
        late = t>-.35*w
        h = t[plane]-t[plane].mean()
        rate = h@a[plane]/max(.01,h@h)
        change = a[late].mean(0)-a[plane].mean(0)
        innovation = change-rate*(t[late].mean()-t[plane].mean())
        cols.append(np.r_[rate,change,innovation])
    return np.concatenate(cols).astype('f')

def build(job):
    folder,r = job
    z = load_track(folder/'estable'/(r['key']+'.npz'))
    s = signal(z)
    if not s:
        return []
    ticks = paths(s,range(7,int(s['at'][-1]+1.e-7)+1))
    out = []
    for tick,v in ticks.items():
        a = tick-r['start']
        offset = (r['T'] or 0.)-a
        # Dos tareas separadas, riesgo de un cruce observado y tiempo condicional.
        present = r['T'] is not None
        y = [present and 0<offset<=5.,present and offset<=0.,not present,
             present,offset,(r['T'] or 0.)-(tick-s['m']['onset'])]
        out.append((evidence(s,tick,v),y))
    return out

def learn():
    from entrenar46 import fit
    jobs = [(BASE45/b,r) for r,b in examples()]
    for b in ('escuela','desarrollo','mixto'):
        jobs.extend((BASE44/b,r) for r in samples(b))
    with ProcessPoolExecutor(8) as pool:
        examples2 = [v for rows in pool.map(build,jobs,chunksize=16) for v in rows]
    x,y = map(np.asarray,zip(*examples2,strict=True))
    np.savez(ROOT/'prefijos.npz',x=x,y=y)
    print(len(jobs),x.shape,flush=True)

def fit_all():
    from entrenar46 import fit
    with np.load(ROOT/'prefijos.npz',allow_pickle=False) as f:
        x,y = f['x'],f['y']
    model = {}
    # El tiempo esperado solo se entrena con curvas que sí llegan al 90 %.
    # La probabilidad de cruce en cinco segundos incluye todas las trayectorias.
    for name,arr in [('horario',x[:,:1]),('optico',x)]:
        for head,mask,target in [('r',np.ones(len(x),dtype=bool),y[:,:3]),
                                 ('p',y[:,3]>0,y[:,5].clip(-22.,22.))]:
            w,_ = fit(arr,target,mask,name+head)
            model.update(w)
    np.savez_compressed(FILE,**model)
    print(sha256(FILE.read_bytes()).hexdigest(),flush=True)

def infer(s,profiles,w):
    if not profiles:
        return {}
    x = np.stack([evidence(s,t,v) for t,v in profiles.items()])
    out = {}
    for name,arr in [('horario',x[:,:1]),('optico',x)]:
        risk = forest(arr,w,name+'r').mean(1)
        dt = forest(arr,w,name+'p')[:,:,0]
        point = np.median(dt,axis=1)
        for j,at in enumerate(profiles):
            out.setdefault(at,{})[name] = dict(risk=float(risk[j,0]),past=float(risk[j,1]),
                never=float(risk[j,2]),lead=float(point[j]),scale=float(dt[j].std()),
                t90=float(point[j]+arr[j,0]))
    return out

if __name__=='__main__':
    learn()
    fit_all()
