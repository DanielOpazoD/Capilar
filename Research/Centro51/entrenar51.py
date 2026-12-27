"""Mismas particiones, capacidad, aleatoriedad y etiquetas para los dos centros."""
from hashlib import sha256
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor,ExtraTreesClassifier
from entrenar49 import saveforest
from reloj49 import DEPTH,forest
from estimar51 import features,residual
from datos51 import train_data
from banco51 import HERE,ROOT

def fit(a,b,view):
    m = {}
    x,_ = features(b,view)
    y = b['target']
    mask = b['has']&((y==0.)|b['valid'])
    training = [
        ('h',residual(a,view),a['target']-a['info'][:,1],3,256),
        ('t',x[b['valid']],y[b['valid']],3,256),
        ('p',np.c_[x,b['g'][:,view,0]][mask],b['valid'][mask],2,384)]
    for j,(key,feat,target,leaf,ntrees) in enumerate(training):
        cls = key=='p'
        algo = ExtraTreesClassifier if cls else ExtraTreesRegressor
        est = algo(n_estimators=ntrees,max_depth=DEPTH,max_features=.24 if cls else .42,
                  min_samples_leaf=leaf,n_jobs=5,random_state=5107+j).fit(feat,target)
        m.update(saveforest(est,cls,key))
        test = feat[::23]
        ref = est.predict_proba(test)[:,1] if cls else est.predict(test)
        assert np.allclose(forest(test,m,key).mean(1),ref,atol=.00001)
        print(view,key,len(target),feat.shape[1],flush=True)
    return m

def main():
    a,b = train_data()
    seals = []
    for j,site in enumerate(('optico','anatomico')):
        state = fit(a,b,j)
        file = ROOT/(site+'.npz')
        np.savez_compressed(file,**state)
        seals.append(sha256(file.read_bytes()).hexdigest()+'  '+file.name)
    (HERE/'pesos.sha256').write_text('\n'.join(seals)+'\n')

if __name__=='__main__':
    main()
