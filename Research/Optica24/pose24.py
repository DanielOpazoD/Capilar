"""Pose parcial de la falange en el fotograma final. Solo características visuales."""
import numpy as np
import cv2 as cv


def descriptor(bgr,tip):
    x,y,r = tip
    # Muestreo en unidades del radio aparente; no se usan ubicaciones absolutas.
    u,v = np.meshgrid(np.linspace(-1.22,1.22,39),np.linspace(-1.32,2.18,53))
    patch = cv.remap(bgr, (x+r*u).astype('f'), (y+r*v).astype('f'),
                     cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101).astype('f')
    b,g,red = cv.split(patch)
    mask = (red>1.13*b)&(red>1.035*g)&(red>44)
    grey = .36*red+.64*g
    relative = grey/max(10,np.median(grey[19:30,15:23]))
    # Límites continuos a ambos lados del eje y curvatura de los pliegues.
    contours = []
    for j in range(10,53,2):
        for side in [mask[j,19:],mask[j,19::-1]]:
            contours.append(np.argmax(np.r_[~side,True])/19.)
    creases = cv.GaussianBlur(relative,(0,0),1.6)-relative
    return np.concatenate((contours, [r/20],
        cv.resize(relative,(11,16),interpolation=cv.INTER_AREA).ravel(),
        cv.resize(creases[25:,:],(12,12),interpolation=cv.INTER_AREA).ravel(),
        cv.resize((red-g)/(red+1),(7,10),interpolation=cv.INTER_AREA).ravel()))


def normal(pose):
    """Normal palmar en coordenadas de cámara, en el centro local."""
    yaw,pitch,roll = np.radians(pose[:3])
    a,b = -np.sin(yaw),np.sin(pitch)*np.cos(yaw)
    return np.array([a*np.cos(roll)-b*np.sin(roll),a*np.sin(roll)+b*np.cos(roll),
                     -np.cos(pitch)*np.cos(yaw)])


def pose_estimate(model, bgr, tip):
    return model.predict(descriptor(bgr,tip)[None])[0]
