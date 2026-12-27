"""Describir el patrón en coordenadas locales. Ninguna detección equivale a T90."""
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import roc_auc_score
from banco45 import load_track
from mapa47 import MAP,HANDS,save
from examenB45 import isolated
from resumen47 import scores

def grid(meta,shift):
    """Centros exactos de los parches de extraer33.read_patch en la imagen de 90 por 160."""
    _,_,roll,dx,dy = meta['pose']
    a = np.deg2rad(roll)
    rotate = np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
    x,y = np.meshgrid(np.linspace(-.51,.51,5),np.linspace(-.48,.48,5))
    pulp = np.c_[x.ravel(),y.ravel()]
    x,y = np.meshgrid(np.linspace(-.76,.76,9),[1.36,1.79,2.2,2.62])
    shaft = np.c_[x.ravel(),y.ravel()]
    uv = np.vstack([pulp@rotate+[dx,dy],pulp+[0.,.13],shaft@rotate])
    return np.asarray(meta['origin'])+shift+meta['radius']*uv

def vector(z,stop):
    if z is None or z['m']['at']>stop:
        return
    t = z['at']-z['m']['onset']
    good = (z['at']<=stop)&(z['support']>=.4)&(z['spread']<1.25)
    # Todos los grupos usan los mismos instantes y filtros previos.
    windows = [(.45,1.3)]+[(a+.35,a+1.35) for a in range(1,7)]
    v = []
    for l,r in windows:
        ix = np.where(good&(t>=l)&(t<r))[0]
        if len(ix)<4:
            return
        v.append(np.median(z['rgb'][ix,:86],axis=0))
    rgb = np.log(np.array(v).astype(float).clip(.025,.99))
    change = 100.*(rgb[1:]-rgb[0])
    red,green,blue = change.transpose(2,0,1)
    light = change.mean(2)
    tone = red-blue+.45*(red-green)
    simple = light[:,:25].mean(1)
    views = [slice(0,25),slice(25,50),slice(50,68),slice(68,86)]
    chroma = np.stack([q[:,s].mean(1) for q in (red-green,red-blue) for s in views])
    # Resumir extensión, contraste local y desplazamiento del centro del cambio.
    local = []
    u,v = np.meshgrid(np.linspace(-1.,1.,5),np.linspace(-1.,1.,5))
    for q in (light,tone):
        d = q[:,:25]-np.median(q[:,50:],axis=1)[:,None]
        center = d[:,[6,7,8,11,12,13,16,17,18]].mean(1)
        a = np.abs(d)
        mass = a.sum(1).clip(.01)
        x,y = (a@axis.ravel()/mass for axis in (u,v))
        grad = np.diff(d,axis=0)
        local.extend([d.mean(1),d.std(1),np.ptp(d,axis=1),center-d.mean(1),x,y,
                 np.hypot(np.diff(x),np.diff(y)),(grad>0.).mean(1),
                 np.max(np.abs(grad),axis=1),np.std(grad,axis=1)])
    return [simple,np.r_[simple,chroma.ravel()],np.r_[simple,chroma.ravel(),np.concatenate(local)]]

def stats(y,p):
    # Cada mano tiene dos positivos y dos negativos para cada objetivo.
    correct = ((p>.5)==y).reshape(-1,4).mean(1)
    return dict(auc=float(roc_auc_score(y,p)),correct=float(correct.mean()),
                fp=int(np.sum((p>.5)&~y)),tp=int(np.sum((p>.5)&y)),
                strata=[int(np.sum(p[i::4]>.5)) for i in range(4)])

def analyze():
    assert (MAP/'sello').read_text()==sha256(Path(__file__).with_name('mapa47.py').read_bytes()).hexdigest()
    rows = []
    complete = []
    available = [0]*4
    for seed in HANDS:
        cases = json.loads((MAP/f'{seed}.json').read_text())
        assert [(r['group'],r['spec']) for r in cases]==[('control',False),('control',True),('normal',False),('normal',True)]
        rows.extend(cases)
        signals = []
        for i,r in enumerate(cases):
            z = load_track(MAP/(r['key']+'.npz'))
            x = vector(z,r['start']+8.)
            if x is not None:
                available[i] += 1
            signals.append(x)
        if all(q is not None for q in signals):
            complete.extend(zip(cases,signals,strict=True))
    learn = np.array([r['seed']<HANDS.start+48 for r,x in complete])
    train,test = int(learn.sum()//4),int((~learn).sum()//4)
    assert train>=12 and test>=12
    result = dict(available=available,train=train,test=test,tasks={},cuts={})
    cases = [dict(key=r['key'],seed=r['seed'],tissue=r['group']=='normal',glare=r['spec'])
             for (r,x),use in zip(complete,learn,strict=True) if not use]
    rng = np.random.default_rng(471095)
    draw = rng.integers(0,test,(5000,test))
    for i,task in enumerate(('tissue','glare')):
        y = np.asarray([r['group']=='normal' if i==0 else r['spec'] for r,x in complete])
        d = {}
        values = []
        for j,method in enumerate(('brillo','color','espacio')):
            X = np.stack([x[j] for r,x in complete])
            model = ExtraTreesClassifier(n_estimators=320,max_features=.5,min_samples_leaf=3,
                         max_depth=6,random_state=47397,n_jobs=1)
            model.fit(X[learn],y[learn])
            p = model.predict_proba(X[~learn])[:,1]
            d[method] = stats(y[~learn],p)
            values.append(((p>.5)==y[~learn]).reshape(-1,4).mean(1))
            for row,z in zip(cases,p,strict=True):
                row[task+'_'+method] = float(z)
        diff = (values[2]-values[1])[draw].mean(1)
        d['ci_spatial_minus_color'] = np.quantile(diff,[.025,.975]).tolist()
        result['tasks'][task] = d
    for limit in ('8','10'):
        d = {}
        for k in ('46','47'):
            values = [isolated(r['cuts'][limit][k],r) for r in rows]
            d[k] = dict(ok=sum(v['ok'] for v in values),fp=sum(v['fp'] for v in values),
                     early=sum(v['early'] for v in values),hit=sum(v['hit'] for v in values),
                     positives=192,negatives=192,hit5=sum(v['hit'] and v['late']<5 for v in values))
        result['cuts'][limit] = d
    result['counts'] = dict(videos=len(rows),gloves=sum(r['glove'] for r in rows),
                            three=sum(r['n']==3 for r in rows))
    save(MAP/'huellas.json',cases)
    save(MAP/'resumen.json',result)
    print(result,flush=True)

if __name__=='__main__':
    analyze()
