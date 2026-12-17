"""El piloto no se usa para entrenar. Comparar en idénticas particiones de manos."""
import numpy as np
from hashlib import sha256
from sklearn.ensemble import ExtraTreesRegressor,ExtraTreesClassifier
from preparar50 import dataset
from entrenar49 import saveforest
from reloj49 import DEPTH
from sondas50 import MODES,HERE,ROOT,forest,summarize,load

def fit():
    u,r,_ = dataset('sensor')
    v,q,_ = dataset('replica')
    assert not {a['seed'] for a in r}&{a['seed'] for a in q}
    x = np.concatenate([u['x'],v['x']])
    g = np.concatenate([u['g'],v['g']])
    y = np.asarray([a['T'] or 0. for a in r+q])
    yes = y>0.
    mask = np.concatenate([u['has'],v['has']])&(y<9.75)
    print('formación',len(y),sum(yes),sum(mask),flush=True)
    seals = []
    for j,mode in enumerate(MODES):
        feat = x[yes,j]
        reg = ExtraTreesRegressor(n_estimators=160,max_features=.42,max_depth=DEPTH,
                    min_samples_leaf=3,n_jobs=5,random_state=5003).fit(feat,y[yes])
        m = saveforest(reg,False,'t')
        assert np.allclose(forest(feat[::37],m,'t').mean(1),reg.predict(feat[::37]),atol=1.e-5)
        if j==14:
            a = np.c_[x[:,j],g[:,0]][mask]
            cls = ExtraTreesClassifier(n_estimators=384,max_features=.25,max_depth=DEPTH,
                  min_samples_leaf=2,n_jobs=5,random_state=5010).fit(a,yes[mask])
            m.update(saveforest(cls,True,'p'))
            assert np.allclose(forest(a[::31],m,'p').mean(1),cls.predict_proba(a[::31])[:,1],atol=1.e-5)
        f = ROOT/('sonda-'+mode+'.npz')
        np.savez_compressed(f,**m)
        seals.append(sha256(f.read_bytes()).hexdigest()+'  '+f.name)
    (HERE/'pesos.sha256').write_text('\n'.join(seals)+'\n')

def pilot():
    d,r,_ = dataset('piloto')
    y = np.array([a['T'] or 0. for a in r])
    yes = y>0
    mode = np.array([a['variant'] for a in r])
    p = summarize(d,load())
    np.savez(ROOT/'sondas-piloto.npz',**p)
    for k in (yes,yes&(mode=='ambos'),yes&(mode=='camara'),yes&(mode=='reanuda')):
        e = abs(p['t'][k]-y[k,None])
        print('MAE',len(e),np.round(np.mean(e,0),3).reshape(3,5))
        print('aciertos',(e<.5).sum(0).reshape(3,5))

if __name__=='__main__':
    fit()
    pilot()
