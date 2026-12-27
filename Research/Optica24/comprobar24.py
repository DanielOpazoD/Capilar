"""Controles externos al ajuste para pose y respuesta de las dos componentes."""
from pathlib import Path
import json
import sys
import numpy as np
import cv2 as cv
import joblib
from fisica import encode,unit,lighting,tissue,rotation,rays,intersect
from extraer import tips
from pose24 import pose_estimate
from mezcla24 import features


def evaluate_pose(model):
    d = rays(108)
    origin = np.array([0,-12.,127.])
    rng = np.random.default_rng(942550)
    errors = {k:[] for k in ('sinPliegues','luzOpuesta','circular')}
    for _ in range(144):
        truth = rng.uniform([-44,-14,-8],[44,14,8])
        pigment = float(rng.uniform(.02,.19))
        for name in errors:
            axes = (8.,10.,8.) if name=='circular' else (8.,10.,6.6)
            z,_,normals = intersect(d,origin,rotation(*truth),axes)
            valid = np.isfinite(z)
            light = unit(np.array([.4 if name=='luzOpuesta' else -.4,-.36,-1.]))
            diffuse,spec,path = lighting(normals[valid],-unit(d[valid]),light)
            frame = np.full(d.shape,.03)
            frame[valid] = diffuse[:,None]*tissue(.045,pigment,path)+.052*spec[:,None]
            bgr = cv.resize(np.rint(255*encode(frame)).astype('uint8')[:,:,::-1],(90,160),interpolation=cv.INTER_AREA)
            found = tips(bgr)
            if found:
                predicted = pose_estimate(model,bgr,found[0])
                errors[name].append(abs(predicted[:3]-truth))
    return {k:dict(found=len(v),mae=np.mean(v,axis=0).round(3).tolist()) for k,v in errors.items()}


def evaluate_colour(model):
    # Ensayo de mezclas con pigmento, luz y ganancias independientes del entrenamiento.
    rng = np.random.default_rng(924370)
    n = 4000
    pigment = rng.uniform(.02,.21,n)
    path = rng.uniform(1,1.38,n)
    deficit = rng.uniform(.20,1,n)
    shine = rng.uniform(.03,.38,n)
    exposure = rng.uniform(.83,1.5,(n,1))
    illum = rng.uniform(.81,1.19,(n,3))
    direct = rng.uniform(.66,.98,(n,1))
    dark = direct*tissue(.045,pigment,path,.94)
    pale = direct*tissue(.045-.037*deficit,pigment,path,.94)
    groups = {}
    for profile in ['srgb','hombro']:
        def sensor(rgb):
            z = rgb*exposure
            y = encode(z) if profile=='srgb' else encode(1.27*z/(1+.72*z),2.55)
            return np.round(255*y)/255
        base = sensor(dark)
        def predict(c):
            return model.predict(features(sensor(c),base,np.zeros_like(base)))
        neutral = predict(dark)
        b = predict(pale)-neutral
        g = predict(dark+illum*shine[:,None])-neutral
        both = predict(pale+illum*shine[:,None])-neutral
        groups[profile] = dict(n=n,deficitMAE=float(np.mean(abs(both[:,0]-deficit))),
                   glossMAE=float(np.mean(abs(both[:,1]-shine))),
                   medianRecovery=float(np.median(both[:,0]/deficit)),
                   falseBloodMedian=float(np.median(g[:,0])),
                   falseBloodP90=float(np.quantile(g[:,0],.9)),
                   lossWithShine=float(np.mean(abs(both[:,0]-b[:,0]))))
    return groups


if __name__=='__main__':
    w = Path(sys.argv[1])
    result = dict(pose=evaluate_pose(joblib.load(w/'pose.joblib')),
                  color=evaluate_colour(joblib.load(w/'mixture.joblib')))
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+'\n')
    print(result)
