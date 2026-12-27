"""Calibración sobre manos posteriores al entrenamiento de ambas redes y al de 54."""
from functools import lru_cache
from hashlib import sha256
import numpy as np
from confianza53 import COLS
from reloj49 import forest
from banco55 import ROOT,HERE

def inputs(m,j,name):
    a,p,u = m['selection'][j],m['calls'][j],m['trust'][j]
    x = m['estimaciones'][j]['temporal' if name=='previo' else name]
    previous = m['selection'][0]['time']
    t,y = a['time'],x['time']
    phases = u['phase']
    clocks = np.array(a['times'])
    q = [a['weight'],a['visible'],a['advantage'],*a['skill'],*phases,*p['state'],*p['seq'],
         *[p[k] for k in COLS],u['resume'],u['spread'],u['noise'],u['variation'],u['gap'],
         *u['hit'],*u['risk'],t,t-previous,p['span']-t,*clocks,*(clocks-t)]
    # Las entradas deben existir también cuando no hay una estimación de reposo.
    if name!='previo':
        q += [y,y-t,abs(y-t),y-previous,x['mad'],x['hit'],x['dispersion'],x['visible'],
              x['resume'],x['glare'],x['resume']-u['resume'],x['visible']-a['visible'],
              y-clocks[-1],y-phases[0],y-clocks[-2],(y-t)/(x['mad']+.1)]
    return np.asarray(q,dtype='f')

def infer(x,p):
    q = forest(x,p,'r')
    means = q.mean(1)
    return np.c_[means,np.median(q[:,:,0],1),q[:,:,0].std(1)]

@lru_cache(None)
def params(name):
    f = 'sesgo-'+name
    h,k = (HERE/(f+'.sha256')).read_text().split()
    if k!=f+'.npz' or sha256((ROOT/k).read_bytes()).hexdigest()!=h:
        raise ValueError('Firma de calibración incompatible')
    with np.load(ROOT/k,allow_pickle=False) as a:
        return dict(a)

def apply(ms,names=('espacio','temporal')):
    selected = [(m,i) for m in ms for i,p in enumerate(m['estimaciones']) if p]
    if not selected:
        return
    for name in names:
        x = np.stack([inputs(m,j,name) for m,j in selected])
        out = infer(x,params(name))
        for (m,j),row in zip(selected,out):
            m['estimaciones'][j][name]['resid'] = row.tolist()

def train(names):
    from entrenar53 import fit
    from muestras55 import dev
    from candidato54 import decide
    a = dev('desarrollo')
    meta,events = [],[]
    for r in a:
        m = r['reader']
        e,d = decide(m)
        visible = [i for i,p in enumerate(m['calls']) if m['estimaciones'][i] and r['T']
                            and p['at']+1.e-7>=r['T']+r['start']]
        for i in visible:
            j = d.get('index')==i
            weight = (1.8 if j else 1.)/np.sqrt(len(visible))
            events.append([r['seed'],i,j,weight,r['T'],m['selection'][i]['time'],r['spec'],r['group']=='retoma'])
            meta.append((m,i))
    t = np.array(events)
    hands = np.unique(t[:,0])
    folds = np.random.default_rng(5512).permutation(len(hands))%5
    split = folds[np.searchsorted(hands,t[:,0])]
    diff = t[:,4]-t[:,5]
    label = np.stack([diff.clip(-1.6,1.6),diff.clip(-.60,.60),diff.clip(-3.,3.),
        np.clip((.65-abs(diff))/.30,0.,1.)],1)
    print(len(hands),len(t),int(t[:,2].sum()),flush=True)
    for name in names:
        x = np.stack([inputs(m,i,name) for m,i in meta])
        assert np.isfinite(x).all()
        out = np.zeros((len(t),6))
        for k in range(6):
            use = split!=k
            assert not set(t[use,0])&set(t[~use,0])
            p = fit(x[use],label[use],t[use,3],'r',96 if k<5 else 220,6,.30)
            if k!=5:
                out[~use] = infer(x[~use],p)
        print(name,flush=True)
        np.savez(ROOT/f'oof-{name}.npz',out=out,t=t,keys=np.array([r['key'] for r in a]))
        f = 'sesgo-'+name
        path = ROOT/(f+'.npz')
        np.savez_compressed(path,**p)
        (HERE/(f+'.sha256')).write_text(sha256(path.read_bytes()).hexdigest()+'  '+path.name+'\n')

if __name__=='__main__':
    import sys
    train(sys.argv[1:] or ('temporal','espacio','previo','onda','curva'))
