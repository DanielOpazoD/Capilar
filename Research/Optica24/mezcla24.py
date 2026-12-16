"""Separación de componentes a partir de pares de color. Sin tiempo ni etiqueta de cámara."""
import numpy as np


def features(current,final,gain):
    # RGB codificado en [0,1], ganancia en logaritmo de la señal codificada.
    f = np.broadcast_to(final,current.shape)
    g = np.broadcast_to(gain,current.shape)
    corrected = current*np.exp(-g)
    log = np.log(np.maximum(.025,corrected)/np.maximum(.025,f))
    delta = corrected**2.2-f**2.2
    return np.concatenate([current,f,g,log,delta,
                           delta[...,1:]-delta[...,:1],log[...,1:]-log[...,:1]],axis=-1)


def train(dest):
    from fisica import tissue
    from sklearn.ensemble import ExtraTreesRegressor
    import joblib
    rng = np.random.default_rng(245719)
    n = 145000
    def u(a,b):
        return rng.uniform(a,b,(n,1))
    # Sin cinética impuesta. La concentración y el brillo se sortean de forma independiente.
    pigment = u(.014,.24).ravel()
    path = u(.98,1.35).ravel()
    deficit = u(0,1)**1.45*(u(0,1)>.30)
    gloss = u(0,.75)**1.6*(u(0,1)>.42)
    strength = u(.53,1.)
    wb = rng.uniform(.76,1.24,(n,3))*u(.95,2.64)
    incident = rng.uniform(.89,1.11,(n,3))
    static = u(0,.24)**2
    gamma = u(1.78,2.4)
    ratio = u(.55,1.57)*rng.uniform(.88,1.12,(n,3))
    def frame(d,s,exposure):
        c = tissue(.045-.037*d.ravel(),pigment,path,.88)
        signal = (c*strength+(s+static)*incident)*wb*exposure
        return np.clip(np.minimum(signal,1)**(1/gamma)+rng.normal(0,.005,(n,3)),0,1)
    current = frame(deficit,gloss,ratio)
    final = frame(np.zeros_like(deficit),0,1.)
    gain = np.log(ratio)/gamma+rng.normal(0,.019,(n,3))
    x = features(current,final,gain)
    y = np.column_stack([deficit,gloss])
    model = ExtraTreesRegressor(n_estimators=28,max_depth=16,min_samples_leaf=12,
                                max_features=.85,n_jobs=6,random_state=251).fit(x,y)
    model.n_jobs = 1
    joblib.dump(model,dest/'mixture.joblib')
    print('Pares de entrenamiento',len(y))


if __name__=='__main__':
    from pathlib import Path
    import sys
    train(Path(sys.argv[1]))
