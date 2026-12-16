"""Contraste espacial temprano con el eje de la falange y sus dos flancos."""
import json
from pathlib import Path
import numpy as np


def summarize(delta):
    # Distintas proyecciones útiles incluso si se desconoce la curva tonal.
    red,green,blue = delta.T
    spectral = np.column_stack([delta,green-red,blue-red,2*green-red-blue])
    return np.quantile(spectral,[.15,.5,.85],axis=0).ravel()


def evidence(obs):
    t = obs['t']
    early = (t>=max(.27,t[0]))&(t<=max(.27,t[0])+.22)
    late = t>=t[-1]-1.5
    if not early.any() or late.sum()<6:
        return None
    def endpoints(name):
        v = obs[name]/255.
        return np.median(v[early],axis=0),np.median(v[late],axis=0)
    now,rest = endpoints('aligned')
    shaft,distal = endpoints('shaft')
    bg0,bg1 = endpoints('background')
    offset = np.log(np.maximum(.035,bg0)/np.maximum(.035,bg1))
    values = [offset,np.median(rest,axis=0),np.median(distal,axis=0)]
    a = np.linspace(-1.,1.,5)
    x,y = np.meshgrid(a,a)
    center = (x*x+y*y).ravel()<=.55
    for exponent in (1.,2.2):
        scale = np.exp(-offset*exponent)
        skin = now**exponent*scale-rest**exponent
        control = shaft**exponent*scale-distal**exponent
        diff = skin-np.median(control,axis=0)
        for section in (skin,control,diff,skin[center],skin[~center]):
            values.append(summarize(section))
        values.append(np.median(skin[center],axis=0)-np.median(skin[~center],axis=0))
        # Los reflejos prolongados por la falange forman una franja.
        flanks = control.reshape(4,9,3).mean(axis=0)
        values.append(summarize(flanks))
        values.append(np.median(skin,axis=0)-np.max(flanks,axis=0))
    return np.concatenate(values)


def train(folder):
    from sklearn.ensemble import ExtraTreesClassifier
    import joblib
    src = folder/'pares'
    x,y = [],[]
    for r in map(json.loads,(src/'truth.jsonl').read_text().splitlines()):
        with np.load(src/'cache'/(r['key']+'.npz')) as f:
            obs = dict(f)
        if str(obs['digest'])!=r['hash']:
            raise ValueError('Hash de entrenamiento')
        if 't' not in obs or obs['t'][0]>.85:
            continue
        v = evidence(obs)
        if v is not None:
            x.append(v)
            y.append(not r['cfg']['control'])
    model = ExtraTreesClassifier(n_estimators=192,min_samples_leaf=3,max_features=.24,
                                 random_state=2462,n_jobs=5).fit(x,y)
    model.n_jobs = 1
    joblib.dump(model,folder/'evidence.joblib')
    print('Casos y controles de aprendizaje',sum(y),len(y)-sum(y))


if __name__=='__main__':
    import sys
    train(Path(sys.argv[1]))
