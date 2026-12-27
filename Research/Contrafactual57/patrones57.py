"""Diagnóstico de patrones. Entrenar una sola vez y puntuar la reserva sin reentrenar."""
from hashlib import sha256
from collections import Counter
import csv,sys
import numpy as np
from sklearn.metrics import roc_auc_score
from gradiente57 import FOLDER,GRIDS
from entrenar53 import fit
from reloj49 import forest
from reconstruir57 import save as package,weights
from banco57 import HERE,OUT,pool_init,save

TASKS = ('tejido','completo')
def source(k):
    with np.load(FOLDER/f'variables-{k}.npz') as f:
        z = dict(f)
    ids = z['ok']
    seed = z['seed']
    slot = z['slot']
    first = np.where(slot<3,0,np.where(slot<6,1,2))
    d = np.where((slot==1)|(slot==4)|(slot==6),1,2)
    assert set(slot)=={1,2,4,5,6,7}
    assert len(set(z['keys']))==len(seed)
    expected = 96 if k=='reserva' else 144
    assert len(set(seed))==expected and len(seed)==expected*6
    return z,dict(seed=seed[ids],label=first[ids],side=d[ids],keys=z['keys'][ids])

def task(data,k):
    y = data['label']
    return ((y!=1),np.ones(len(y),bool)) if k=='tejido' else (y==0,y!=1)

def stats(scores,y,threshold):
    out = scores>threshold
    return dict(auc=float(roc_auc_score(y,scores)),positive=int(y.sum()),negative=int((~y).sum()),
        tp=int(np.sum(y&out)),fp=int(np.sum((~y)&out)),threshold=float(threshold))

def train():
    raw,q = source('entreno')
    assert q['seed'].max()<1580001
    ids = np.unique(q['seed'])
    fold = (np.random.default_rng(57098).permutation(len(ids))%5)[np.searchsorted(ids,q['seed'])]
    result,params = {},{}
    for j,k in enumerate(TASKS):
        y,subset = task(q,k)
        result[k] = {}
        for i,g in enumerate(GRIDS):
            prefix = chr(65+j*len(GRIDS)+i)
            x = raw[g].astype('f')
            scores = np.zeros(len(y))
            for n in range(6):
                ix = subset&(fold!=n)
                w = np.where(y[ix],1./y[ix].mean(),1./(1.-y[ix].mean()))
                assert not set(q['seed'][ix])&set(q['seed'][fold==n])
                m = fit(x[ix],y[ix].astype(float),w,'g',160,3,.35)
                if n<5:
                    scores[fold==n] = forest(x[fold==n],m,'g').mean(1)
                else:
                    params.update({prefix+key[1:]:val for key,val in m.items()})
            threshold = scores[subset&~y].max()
            params[prefix+'threshold'] = threshold
            result[k][g] = stats(scores[subset],y[subset],threshold)
            print(k,g,result[k][g],flush=True)
    package('patrones57',params)
    save(HERE/'datos/GradienteDesarrollo.json',result)

def infer(features):
    params = weights('patrones57')
    out = {}
    for j,k in enumerate(TASKS):
        out[k] = {}
        for i,g in enumerate(GRIDS):
            prefix = chr(65+j*len(GRIDS)+i)
            score = forest(np.atleast_2d(features[g]),params,prefix).mean(1)
            out[k][g] = score,float(params[prefix+'threshold'])
    return out

def paired(q,k,scores):
    # Comparación dentro de cada recorrido, con remuestreo por mano completa.
    p = {(s,d,l):i for i,(s,d,l) in enumerate(zip(q['seed'],q['side'],q['label'],strict=True))}
    ids = []
    for s,d,l in p:
        target = 1 if k=='tejido' else 2
        if (l in (0,2) if k=='tejido' else l==0) and (s,d,target) in p:
            ids.append((s,p[s,d,l],p[s,d,target]))
    t,a,b = np.asarray(ids).T
    hands,ix = np.unique(t,return_inverse=True)
    out = {}
    matched = {}
    def ci(v):
        n = len(hands)
        group = np.c_[np.bincount(ix,weights=v),np.bincount(ix)]
        m = np.random.default_rng(57789).multinomial(n,np.full(n,1./n),size=5000)@group
        return np.percentile(m[:,0]/m[:,1],[2.5,97.5]).tolist()
    for g,(v,_) in scores.items():
        hit = (v[a]>v[b]).astype(float)+.5*(v[a]==v[b])
        matched[g] = hit
        out[g] = dict(pairs=len(t),hands=len(hands),correct=float(hit.sum()),fraction=float(hit.mean()),ci=ci(hit))
    for g,h in [('adaptativa49','fija49'),('adaptativa49','base25'),('adaptativa49','media'),('densa81','media')]:
        diff = matched[g]-matched[h]
        out[g+'-'+h] = dict(delta=float(diff.mean()),ci=ci(diff))
    return out

def seal():
    from orden57 import tag
    lines = (HERE/'gradientes.sha256').read_text()
    for line in lines.splitlines():
        h,name = line.split()
        assert sha256((HERE/name).read_bytes()).hexdigest()==h,name
    return sha256((tag()+lines).encode()).hexdigest()

def evaluate():
    signature = seal()
    z,q = source('reserva')
    assert q['seed'].min()>=1587001
    m = infer(z)
    out = dict(seal=signature,n=len(z['seed']),hands=len(set(z['seed'])),maps=len(q['seed']),
               usable_hands=len(set(q['seed'])),counts={str(k):int(v) for k,v in Counter(q['label']).items()})
    for k in TASKS:
        y,base = task(q,k)
        out[k] = dict(pairs=paired(q,k,m[k]))
        for name,group in [('todas',base),('simple',base&(q['seed']<1588001)),('doble',base&(q['seed']>=1588001))]:
            out[k][name] = {g:stats(v[group],y[group],t) for g,(v,t) in m[k].items()}
        print(k,out[k]['todas'],out[k]['pairs']['adaptativa49-fija49'])
    slots = {j:i for i,j in enumerate(z['ok'])}
    with (OUT/'Gradientes.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f)
        w.writerow(['mano','video','toma','disponible']+[k+'_'+g for k in TASKS for g in GRIDS])
        for j,(s,key,l) in enumerate(zip(z['seed'],z['keys'],z['slot'],strict=True)):
            w.writerow([s,key,l,int(j in slots)]+[float(m[k][g][0][slots[j]]) if j in slots else None
                        for k in TASKS for g in GRIDS])
    assert seal()==signature
    save(HERE/'datos/Gradientes.json',out)

if __name__=='__main__':
    pool_init()
    if sys.argv[1]=='entrenar':
        train()
    elif sys.argv[1]=='evaluar':
        evaluate()
