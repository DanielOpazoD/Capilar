"""Inferencia sobre observaciones. No hay acceso a las etiquetas del generador."""
import json
from pathlib import Path
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import gaussian_filter1d
from lector import fit_curve
from mezcla24 import features
from pose24 import normal
from evidencia24 import evidence


def log_change(x,tail):
    y = np.log(np.maximum(x,.035))
    return y-np.median(y[tail],axis=0)


def camera(shaft,background,tail):
    # El fondo sigue la exposición y el balance. En la falange una franja de
    # luz local tiende a sesgar hacia arriba, sobre todo cerca del eje.
    bg = log_change(background,tail)
    tissue = log_change(shaft,tail)
    delta = np.median(tissue,axis=1)
    spread = np.quantile(tissue,.85,axis=1)-np.quantile(tissue,.15,axis=1)
    trust = np.exp(-(spread/.075)**2-((delta-bg)/.09)**2)
    combined = trust*delta+(1-trust)*bg
    # Regularizar hacia cámara fija si el balance es inestable o la referencia
    # lateral discrepa del fondo. Ponderación común para conservar cromaticidad.
    reliability = .40+.48*np.mean(trust,axis=1,keepdims=True)
    return gaussian_filter1d(combined*reliability,1.,axis=0)


def separate(model,values,tail,g):
    base = np.median(values[tail],axis=0)
    x = features(values,base,g[:,None,:])
    y = model.predict(x.reshape(-1,x.shape[-1])).reshape(*values.shape[:2],2)
    return y-np.median(y[tail],axis=0)


def measure(t,values,g,model,detail=False):
    tail = t>=t[-1]-1.5
    early = t<t[0]+.20
    signal = separate(model,values,tail,g)
    blood,shine = signal[:,:,0],signal[:,:,1]
    start = np.median(blood[early],axis=0)
    gloss = np.median(shine[early],axis=0)
    ok = ((np.max(values[early],axis=(0,2))<.987)&
          (np.min(np.median(values[tail],axis=0),axis=1)>.075))
    selected = ok & (start>.13) & (gloss<.085)
    out = dict(zones=int(selected.sum()),usable=int(ok.sum()),power=float(np.median(start)),
               gloss=float(np.quantile(gloss,.88)))
    if detail:
        out.update(mapBlood=start.round(3).tolist(),mapGloss=gloss.round(3).tolist())
    if selected.sum()<6:
        return dict(out,reason='soporte')
    # Excluir lugares donde domina el brillo estimado. Pesos fijos en el tiempo.
    weights = np.where(selected,np.clip(start,0,.8)/(1+np.maximum(gloss,0)*26),0)
    s = np.average(blood,axis=1,weights=weights)
    strength = np.median(s[early])
    if detail:
        out.update(time=t[::3].round(3).tolist(),curve=s[::3].round(4).tolist())
    if strength<.19 or np.std(s[tail])>.13*strength:
        return dict(out,reason='contraste')
    duration,a,shape,err,ok = fit_curve(t,s,early)
    if not ok:
        return dict(out,reason='ajuste')
    out.update(candidate=duration,shape=shape,scale=a,residual=err)
    if a>2.45 or err>.075 or duration>.74*t[-1]:
        return dict(out,reason='ajuste')
    return dict(out,value=duration,reason='cifra')


def select(t,values,gain,model,detail=False):
    # Cámara fija y compensada compiten con el mismo soporte espacial.
    fixed = measure(t,values,np.zeros_like(gain),model,detail)
    adapted = measure(t,values,gain,model,detail)
    # Solo corregir si hay una deriva apreciable y mejora la coherencia del ajuste.
    drift = np.quantile(np.max(abs(gain),axis=1),.95)
    use = drift>.035 and 'value' in adapted and (
        'value' not in fixed or adapted['residual']<fixed['residual']*.90)
    result = dict(adapted if use else fixed)
    result.update(adaptive=bool(use))
    return result, fixed.get('value'), adapted.get('value')


def read(obs,model,angular,gate,ablate=False,detail=False):
    out = {}
    if 'pose' not in obs:
        return dict(reason='localización')
    pose,tip = obs['pose'],obs['tip']
    out.update(angles=pose[:3].tolist(),center=(tip[:2]+tip[2]*pose[3:]).tolist(),tip=tip.tolist(),
               normal=normal(pose).tolist(),radius=angular['radius'])
    if 't' not in obs or obs['t'][-1]<10 or obs['t'][0]>.85:
        return dict(out,reason='tiempo')
    t = obs['t']
    gain = camera(obs['shaft']/255.,obs['background']/255.,t>=t[-1]-1.5)
    feat = evidence(obs)
    vote = 0. if feat is None else float(gate.predict_proba(feat[None])[0,1])
    result,fixed,adapted = select(t,obs['aligned']/255.,gain,model,detail)
    out.update(gain=float(np.max(abs(gain))),onset=float(obs['onset']),vote=vote,
               unfiltered=result.get('value'))
    if ablate:
        flat = select(t,obs['central']/255.,gain,model)[0]
        out.update(fixed=fixed,flat=flat.get('value'),adapted=adapted)
    if vote<.72:
        for k in ('fixed','flat','adapted'):
            if k in out:
                out[k] = None
        result.pop('value',None)
        result['reason'] = 'sin evidencia'
    return dict(out,**result)


def init(root):
    global MODEL, ANGULAR, GATE
    import joblib
    MODEL = joblib.load(root/'mixture.joblib')
    GATE = joblib.load(root/'evidence.joblib')
    ANGULAR = json.loads((root/'angular.json').read_text())


def predict(job):
    path,ablate = job
    with np.load(path) as o:
        obs = dict(o)
    prev = json.loads(str(obs.pop('previous')))
    return dict(key=path.stem,hash=str(obs.pop('digest')),previous=prev.get('trial90'),
                **read(obs,MODEL,ANGULAR,GATE,ablate))


if __name__=='__main__':
    root,split,output = Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
    files = sorted((root/split/'cache').glob('*.npz'))
    if not files:
        raise ValueError('Faltan observaciones')
    with ProcessPoolExecutor(6,initializer=init,initargs=(root,)) as pool, output.open('x') as f:
        for row in pool.map(predict,((p,split!='anterior') for p in files),chunksize=6):
            print(json.dumps(row,allow_nan=False),file=f)
