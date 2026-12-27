from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import sys
import cv2 as cv
import numpy as np
from extraer import tips
from escena import Scene
from fisica import target, encode
from pose24 import descriptor

cv.setNumThreads(1)


def pose_sample(index):
    rng = np.random.default_rng(342000+index)
    yaw,pitch,roll = rng.uniform([-48,-16,-10],[48,16,10])
    scene = Scene(w=108,auto=False,seed=index,neighbor=bool(index%2),yaw=yaw,pitch=pitch,roll=roll,
                  pigment=rng.uniform(.015,.23),sat=rng.uniform(.76,.99))
    optical = scene.render(15,True)[1]
    if index%3:
        optical *= target(np.asarray(cv.mean(optical)[:3]))
    optical *= rng.uniform(.85,1.12,3).astype('f')
    rgb = encode(optical,rng.choice([0,1.83,2.2]))*255
    frame = np.clip(rgb+rng.normal(0,2,rgb.shape),0,255).astype('uint8')
    # Compresión y reescalado alternativos al banco final de vídeos.
    _,data = cv.imencode('.jpg',frame[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,int(rng.integers(55,95))])
    bgr = cv.resize(cv.imdecode(data,cv.IMREAD_COLOR),(90,160),interpolation=cv.INTER_AREA)
    candidates = tips(bgr)
    if not candidates:
        return None
    center = [45,80]+270*scene.contact[:2]/scene.contact[2]
    tip = min(candidates,key=lambda a:np.linalg.norm(a[:2]-center))
    dx,dy = (center-tip[:2])/tip[2]
    if np.hypot(dx,dy)>1.08:
        return None
    return descriptor(bgr,tip),np.array([yaw,pitch,roll,dx,dy])


def train_pose(dest):
    from sklearn.ensemble import ExtraTreesRegressor
    import joblib
    with ProcessPoolExecutor(6) as pool:
        rows = [r for r in pool.map(pose_sample,range(2800),chunksize=16) if r is not None]
    x,y = map(np.stack,zip(*rows))
    # Normalización de las salidas para que entrenamiento angular y posición pesen por igual.
    from sklearn.compose import TransformedTargetRegressor
    from sklearn.preprocessing import StandardScaler
    model = TransformedTargetRegressor(regressor=ExtraTreesRegressor(n_estimators=96,min_samples_leaf=2,
                max_features=.28,n_jobs=5,random_state=241),transformer=StandardScaler()).fit(x,y)
    model.regressor_.n_jobs = 1
    joblib.dump(model,dest/'pose.joblib')
    print('Vistas entrenadas',len(rows))


if __name__=='__main__':
    train_pose(Path(sys.argv[1]))
