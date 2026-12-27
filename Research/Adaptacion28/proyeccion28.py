"""Contraste óptico propuesto en revisión. Un eje que elimina dos componentes."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import json
import sys
import numpy as np
from scipy.interpolate import interp1d
from sklearn.metrics import roc_auc_score
from optica27 import density,INNER
from transferir28 import RED,FOLD,TIME
from evaluar26 import read,avg
from banco28 import PAIRS
from datos28 import TOTAL
from destellos28 import register

M=np.cross(np.ones(3),RED)
M/=np.linalg.norm(M)


def r2(x,y):
    pred=np.empty_like(y)
    for i in range(4):
        test=FOLD==i
        train=~test
        b=np.sum(x[train]*y[train],axis=0)/(np.sum(x[train]**2,axis=0)+1.e-5)
        pred[test]=x[test]*np.maximum(0.,b)
    return np.clip(1.-np.sum((y-pred)**2,axis=0)/np.maximum(np.sum(y*y,axis=0),1.e-8),0.,1.)


def measure(a,b,c):
    # Segundo eje como control sin anular el color de la recuperación.
    dirs=np.column_stack([M,[0.,1.,0.]])
    f=r2(b@dirs,c@dirs)
    p=r2(a@dirs,(b+c)@dirs*.5)
    return np.r_[f,p]


def signature(t,rgb):
    field=density(rgb,t>=t[-1]-1.4)[0]
    a=field[:,INNER].mean(1)
    b=field[:,25:43:2].mean(1)
    c=field[:,26:43:2].mean(1)
    sample=interp1d(t,np.stack([a,b,c]),axis=1,bounds_error=False,fill_value='extrapolate')(TIME)
    return measure(*sample)


def extract(path):
    with np.load(path) as f:
        a=signature(f['t'],np.concatenate([f['aligned'],f['shaft'][:,:18]],1))
        return path.stem,str(f['digest']),a


def matrix():
    # Parejas con idénticos parches medios, recuperación, perturbación
    # cromática de falange y ruido. Sólo se añade el foco a la yema.
    rng=np.random.default_rng(28601)
    n=256
    t=TIME[None,:,None]
    duration=rng.uniform(.85,7.50,(n,1,1))
    shape=rng.uniform(.7,1.75,(n,1,1))
    wave=10**(-(t/duration)**shape)
    gain=rng.uniform(-.04,.04,(n,1,1))*wave
    blood=rng.uniform(.13,.30,(n,1,1))*np.array([.05/.27,1.,.26/.27])*wave
    eps=rng.normal(0.,.0026,(n,3,len(TIME),3))
    light=rng.uniform(.055,.18,(n,1,1))*np.array([.56,1.,.63])*wave
    result={}
    for camera in ('lineal','gamma','mezcla','colineal'):
        illum=light if camera!='colineal' else .65*blood
        x=[]
        for together in [False,True]:
            logs=np.stack([gain+blood+int(together)*illum,gain+.8*illum,gain+1.1*illum],axis=1)
            if camera=='gamma':
                logs=logs*.78
            if camera=='mezcla':
                # Mezcla deliberadamente distinta manteniendo fijo el eje.
                logs=np.log(np.exp(logs)@np.array([[.84,.02,.21],[.12,.96,.10],[.04,.02,.69]]))
            x.append(np.stack([measure(*v) for v in logs+eps]))
        y=np.repeat([0,1],n)
        z=np.concatenate(x)
        result[camera]=dict(pairs=n,projected=round(float(roc_auc_score(y,z[:,2])),5),
                            raw=round(float(roc_auc_score(y,z[:,3])),5),
                            F=avg(z[:,0]),only=avg(x[0][:,2]),both=avg(x[1][:,2]))
    return result


def evaluate(h,out):
    register()
    report=dict(matrix=matrix(),videos={})
    for s in ['ciego','cambio','repuntes']:
        truth=read(h/s/'truth.jsonl',TOTAL[s])
        pred=read(h/s/'pred28.jsonl',TOTAL[s])
        jobs=[h/s/'cache'/(k+'.npz') for k,p in pred.items() if 'shared' in p and truth[k]['variant'] in PAIRS]
        with ProcessPoolExecutor(4) as pool:
            data=list(pool.map(extract,jobs,chunksize=12))
        if any(truth[k]['hash']!=d for k,d,_ in data):
            raise ValueError('Huella distinta')
        y=[truth[k]['variant'] in ('AA','BB') for k,_,_ in data]
        x=np.stack([a for _,_,a in data])
        def area(column):
            return round(float(roc_auc_score(y,column)),5)
        report['videos'][s]=dict(n=len(data),F=avg(x[:,0]),P=area(x[:,2]),raw=area(x[:,3]),
                                product=area(x[:,0]*x[:,2]),previous=area([pred[k]['shared'] for k,_,_ in data]))
    print(report)
    (out/'Proyeccion.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:3]))
