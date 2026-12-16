"""Experimento separado de pose con iluminación y forma variables."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
import cv2 as cv
from fisica import rays,intersect,unit,rotation,lighting,tissue,encode,target
from extraer import tips
from pose24 import descriptor

cv.setNumThreads(1)


def render(task):
    seed,side = task
    rng = np.random.default_rng(seed)
    yaw,pitch,roll = rng.uniform([-46,-15,-9],[46,15,9])
    d = rays(108)
    center = np.array([rng.uniform(-6,3),rng.uniform(-15,-9),rng.uniform(119,136)])
    axes = rng.uniform([7.6,9.6,6.35],[8.4,10.4,6.85])
    rot = rotation(yaw,pitch,roll)
    dep,p,n = intersect(d,center,rot,axes)
    valid = np.isfinite(dep)
    x,y,z = p[valid].T
    lx = rng.uniform(-.75,.75) if side is None else side
    light = unit(np.array([lx,rng.uniform(-.5,.1),-1.]))
    diffuse,spec,path = lighting(n[valid],-unit(d[valid]),light)
    level = rng.uniform(.015,.21)
    reflectance = tissue(.045,level,path,rng.uniform(.76,1.))
    crease_origin = rng.uniform(13.5,15.)
    folds = sum(np.exp(-((y-k-.04*x*x)/.26)**2) for k in [crease_origin,crease_origin+1.2,31.])
    diffuse *= 1-rng.uniform(.08,.28)*folds
    frame = np.full(d.shape,.03)*[.7,.9,1.1]
    frame[valid] = reflectance*diffuse[:,None]+rng.uniform(.01,.14)*spec[:,None]
    if seed%2:
        frame *= target(np.asarray(cv.mean(frame)[:3]))
    frame *= rng.uniform(.89,1.11,3)
    rgb = encode(frame,rng.choice([0,1.85,2.55]))*255
    data = np.clip(rgb+rng.normal(0,2,rgb.shape),0,255).astype('uint8')
    _,jpg = cv.imencode('.jpg',data[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,int(rng.integers(60,96))])
    bgr = cv.resize(cv.imdecode(jpg,cv.IMREAD_COLOR),(90,160),interpolation=cv.INTER_AREA)
    found = tips(bgr)
    if not found:
        return None
    tip = found[0]
    pos = center+rot@[0,0,-axes[2]]
    dx,dy = (([45,80]+270*pos[:2]/pos[2])-tip[:2])/tip[2]
    return descriptor(bgr,tip),np.array([yaw,pitch,roll,dx,dy])


def sample(pool,start,n,side):
    pairs = list(pool.map(render,((i,side) for i in range(start,start+n)),chunksize=24))
    return tuple(map(np.stack,zip(*(v for v in pairs if v is not None))))


def run(dest):
    import joblib
    from sklearn.ensemble import ExtraTreesRegressor
    from sklearn.compose import TransformedTargetRegressor
    from sklearn.preprocessing import StandardScaler
    base = joblib.load(dest/'pose.joblib')
    with ProcessPoolExecutor(7) as pool:
        x,y = sample(pool,503000,4800,None)
        new = TransformedTargetRegressor(regressor=ExtraTreesRegressor(n_estimators=112,
                max_features=.28,n_jobs=6,min_samples_leaf=2,random_state=248),transformer=StandardScaler()).fit(x,y)
        new.regressor_.n_jobs = 1
        joblib.dump(new,dest/'luz.joblib')
        xc,yc = sample(pool,603000,500,None)
        residual = np.abs(new.predict(xc)-yc)
        radii = np.sort(residual,axis=0)[int(np.ceil(.9*(len(yc)+1)))-1]
        result = dict(n=len(y),calibration=len(yc),radius=radii[:3].round(2).tolist())
        for name,side in [('izquierda',-.55),('frontal',0.),('derecha',.55)]:
            # Cada semilla mantiene los mismos parámetros y cambia únicamente la luz.
            xt,yt = sample(pool,730000,240,side)
            item = dict(n=len(yt))
            for k,m in [('anterior',base),('nuevo',new)]:
                err = abs(m.predict(xt)-yt)
                item[k] = dict(mae=err.mean(axis=0)[:3].round(3).tolist(),
                               pos=float(np.mean(np.linalg.norm(err[:,3:],axis=1))))
                if k=='nuevo':
                    item['coverage'] = (err<=radii).mean(axis=0)[:3].round(4).tolist()
            result[name] = item
        return result


if __name__=='__main__':
    result = run(Path(sys.argv[1]))
    print(result)
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
