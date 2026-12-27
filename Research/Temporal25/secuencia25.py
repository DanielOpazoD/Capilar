"""Decodificación supervisada de trayectorias completas, sin etiquetas de la escena."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import joblib
import numpy as np
from scipy.optimize import isotonic_regression
from estado25 import invert
from senal25 import signal
from ajustar25 import fit


def trajectory(obs,model):
    """Curvas de déficit, luz, color y movimiento sobre el mismo reloj del vídeo."""
    s = invert(obs)
    t = s['t']
    early = t<t[0]+.21
    ml = signal(model,s)
    raw = s['raw']
    base = s['base']
    log_rgb = np.log(np.maximum(.008,base+s['delta'])/np.maximum(.008,base))
    center = log_rgb[:,:25].mean(axis=1)
    shaft = np.median(log_rgb[:,25:],axis=1)
    local = center-shaft
    contrast = local[:,1]-local[:,0]
    chroma = log_rgb[:,:,1]-log_rgb[:,:,0]
    # Restar el campo periférico, conservando varias proyecciones independientes.
    inner = np.array([6,7,8,11,12,13,16,17,18])
    v = chroma[:,inner].mean(axis=1)-np.median(chroma[:,25:],axis=1)
    glint = s['glint'][:,:25]
    curves = np.column_stack([raw,ml,contrast,v,local[:,1],center[:,1],
           np.quantile(chroma[:,:25],.70,axis=1)-np.median(chroma[:,25:],axis=1),
           local[:,2],local[:,0],glint.mean(axis=1),glint.max(axis=1),
           s['exposure'][:,1],s['bg'][:,1],np.mean(abs(s['residual'][:,:25]),axis=(1,2)),
           np.linalg.norm(s['position'],axis=1),np.linalg.norm(s['displacement'],axis=1)])
    amp = np.median(curves[early],axis=0)
    blend = .65*raw/max(.14,amp[0])+.35*ml/max(.11,amp[1])
    f = fit(t,blend)
    anchor = np.clip(f['duration'],.5,10) if f else 4.
    scaled = curves/np.maximum(.045,np.abs(amp))
    ticks = np.array([.15,.28,.4,.55,.7,.85,1.,1.18,1.45,1.8,2.2])
    timeline = np.linspace(.28,9.5,41)
    def resample(axis):
        return np.stack([np.interp(axis,t,z) for z in scaled.T])
    shape = resample(timeline)
    # Fracciones de recuperación relativas, anchura y área de las curvas.
    profiles = []
    for a in shape[:8]:
        r = isotonic_regression(a,increasing=False).x
        at = np.interp([.75,.5,.3,.2,.1],r[::-1],timeline[::-1])
        area = np.trapezoid(np.clip(a,0,1),timeline)
        profiles.extend([*at,area,np.mean(np.abs(a-r))])
    absolute = np.r_[profiles,anchor,shape[:8,::4].ravel()]
    pooled = np.r_[amp,resample(anchor*ticks)[:10].ravel(),np.mean(base[:25],axis=0),
                   np.mean(np.abs(curves[:,9:]),axis=0),
                   f['scale'] if f else 1,f['shape'] if f else 1,f['error'] if f else 1]
    return absolute,pooled,float(anchor)


def init(root):
    global SENSOR
    SENSOR = joblib.load(root/'senal.joblib')


def embed(path):
    with np.load(path) as f:
        obs = dict(f)
    if 't' not in obs or obs['t'][0]>.85 or obs['t'][-1]<10 or np.max(np.diff(obs['t']))>.85:
        return None
    a,p,anchor = trajectory(obs,SENSOR)
    return path.stem,str(obs['digest']),a,p,anchor


def train(root):
    from sklearn.ensemble import ExtraTreesRegressor
    folder = root/'serie'
    files = sorted((folder/'cache').glob('*.npz'))
    if len(files)!=768:
        raise ValueError('Faltan archivos de entrenamiento')
    with ProcessPoolExecutor(7,initializer=init,initargs=(root,)) as pool:
        samples = [s for s in pool.map(embed,files,chunksize=6) if s is not None]
    truth = {r['key']:r for r in map(json.loads,(folder/'truth.jsonl').read_text().splitlines())}
    if any(truth[k]['hash']!=h for k,h,*_ in samples):
        raise ValueError('Huella incorrecta')
    keys,_,absolute,pooled,anchors = zip(*samples)
    y = np.array([truth[k]['cfg']['t90'] for k in keys])
    # Dos lecturas: duración directa e incremento logarítmico sobre el ajuste físico.
    models = []
    for x,target in [(np.column_stack([absolute,pooled]),y),(pooled,np.log(y/anchors))]:
        m = ExtraTreesRegressor(n_estimators=192,min_samples_leaf=3,max_features=.42,
                                n_jobs=6,random_state=25259).fit(x,target)
        m.n_jobs = 1
        models.append(m)
    joblib.dump(models,root/'temporal.joblib')
    print(len(samples),'secuencias de',len({truth[k]['group'] for k in keys}),'escenas')


def decode(models,desc):
    absolute,pooled,anchor = desc
    direct = float(models[0].predict(np.r_[absolute,pooled][None])[0])
    ratio = float(models[1].predict(pooled[None])[0])
    return direct,float(anchor*np.exp(np.clip(ratio,-.7,.7))),anchor


if __name__=='__main__':
    train(Path(sys.argv[1]))
