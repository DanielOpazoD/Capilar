"""Comparar en las mismas lecturas todas las combinaciones de familias y sus errores conjuntos."""
import itertools,json,sys
import numpy as np
import torch
from banco51 import ROOT,save
from estimar51 import predict
from espacial51 import spatial,direct
from datos51 import observe_set

NAMES = ('previo','correccion','cruce','bosque','espacio')

def infer(batch,j):
    p = predict(batch,j)
    p['net'],p['wide'] = spatial(batch,j)
    p['raw'] = direct(batch,j)
    p['has'] = batch['has']
    p['prior'] = batch['info'][:,1]
    p['span'] = batch['at']-batch['onset']
    p['at'] = batch['at']
    return [{k:float(x) for k,x in zip(p,vals,strict=True)} for vals in zip(*p.values(),strict=True)]

def compute(name):
    if name=='examen':
        from examen51 import sealed
        sealed()
    torch.set_num_threads(1)
    rows,batch = observe_set(name)
    opts = [infer(batch,j) for j in range(2)]
    for r in rows:
        i = r['index']
        r['clocks'] = None if i is None else [q[i] for q in opts]
    save(ROOT/f'pronosticos-{name}.json',rows)
    return rows

def load(name):
    return json.loads((ROOT/f'pronosticos-{name}.json').read_text())

def clocks(p):
    old = p['prior']
    fixed = old+np.clip(.5*(p['correction']+p['average']),-.85,.85)
    return np.array([old,fixed,p['raw'],p['clock'],p['net']])

def common(r):
    return bool(r['T'] and r['clocks'] and r['prior'] and r['clocks'][0]['prior']
             and r['prior']['at']>=r['start']+r['T']-1.e-7)

def performance(err):
    return dict(n=len(err),mae=float(np.mean(abs(err))),bias=float(np.mean(err)),
           hits=int(np.sum(abs(err)<.5)),large=int(np.sum(abs(err)>=1.)))

def grid(rows,view=0,confirmed=True):
    # Los relojes entrenados al cierre tardío se comparan solo en tramos largos.
    a = [r for r in rows if common(r)] if confirmed else [
        r for r in rows if r['T'] and r['clocks'] and r['clocks'][0]['span']>=9.8-1.e-7
        and r['clocks'][0]['at']>=r['start']+r['T']-1.e-7]
    ix = (0,1,2,4) if confirmed else (2,3,4)
    x = np.stack([clocks(r['clocks'][view]) for r in a])[:,ix]
    y = np.array([r['T'] for r in a])
    keys = [NAMES[i] for i in ix]
    diff = x-y[:,None]
    candidates = {}
    for n in range(1,len(keys)+1):
        for subset in itertools.combinations(range(len(keys)),n):
            names = '+'.join(keys[k] for k in subset)
            candidates[names] = performance(x[:,subset].mean(1)-y)
    comparisons = {}
    for i,j in itertools.combinations(range(len(keys)),2):
        ei,ej = diff[:,i],diff[:,j]
        bad = (abs(ei)>=.5)&(abs(ej)>=.5)
        comparisons[keys[i]+'+'+keys[j]] = dict(corr=float(np.corrcoef(ei,ej)[0,1]),
             fail=int(bad.sum()),same=int((bad&(ei*ej>0.)).sum()),
             close_wrong=int((bad&(abs(ei-ej)<.25)).sum()),
             complementary=int(((abs(ei)<.5)!=(abs(ej)<.5)).sum()))
    together = (abs(diff)>=.5).all(1)
    same = together&((diff>0).all(1)|(diff<0).all(1))
    return dict(n=len(y),names=keys,means=candidates,pairs=comparisons,all_wrong=int(together.sum()),
           all_same=int(same.sum()),all_close=int((same&(np.ptp(diff,axis=1)<.5)).sum()))

def report(name):
    rows = compute(name)
    for test in (True,False):
        c = grid(rows,0,test)
        print(name,c['n'],c['all_wrong'],c['all_same'],flush=True)
        for k,s in c['means'].items():
            print(k,round(s['mae'],3),s['hits'],s['large'])
        print({k:round(s['corr'],2) for k,s in c['pairs'].items()},flush=True)

if __name__=='__main__':
    for arg in sys.argv[1:]:
        report(arg)
