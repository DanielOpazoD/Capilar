"""Combinaciones calibradas sólo en dos antiguas series de desarrollo."""
from hashlib import sha256
from pathlib import Path
import json
import math
import sys
import joblib
import numpy as np
from scipy.optimize import minimize
import torch
from entrenar27 import models,predict
from evidencia27 import evidence,vote
from evaluar26 import read,performance
from escenas27 import SETS
from contraste26 import amplitude

DEV={'cruzados':1680,'auditoria':1440}
INPUTS={'combined':['dual','prior','plain','x'],
        'noShaft':['dual','prior','plain'],'noOD':['dual','prior']}
ARMS=['dual','prior','plain','x','noOD','noShaft','combined','expanded']


def count(s):
    if s in DEV:
        return DEV[s]
    _,n,m=SETS[s]
    return n*m


def features(z,w,s):
    src=w if s in DEV else z
    baseline=read(src/s/'doble.jsonl',count(s))
    phys=read(z/(s+'-fisica.jsonl'),count(s))
    if set(baseline)!=set(phys):
        raise ValueError('Observaciones inconsistentes')
    results={}
    for key,p in baseline.items():
        if phys[key]['hash']!=p['hash']:
            raise ValueError('Registro inválido')
        v={k:p[k] for k in ('key','hash','dual','old','net','score','chromatic') if k in p}
        v['physical']=phys[key].get('optical')
        v['check']=phys[key].get('check')
        results[key]=v
    with np.load(z/(s+'.npz')) as data:
        keys=data['keys'].tolist()
        hashes=data['hashes'].tolist()
        if len(set(keys))!=len(keys) or any(results[k]['hash']!=h for k,h in zip(keys,hashes,strict=True)):
            raise ValueError('Identidad de secuencia')
        votes=vote(joblib.load(z/'evidencia.joblib'),evidence(data['x']))
        for k,prob in zip(keys,votes,strict=True):
            results[k]['support']=float(prob)
            if results[k].get('old') is None:
                with np.load(src/s/'cache'/(k+'.npz')) as obs:
                    results[k]['amplitude']=amplitude(obs)
        for view in ('x','plain','prior'):
            if view=='prior':
                file=(w if s in DEV else z/'rgb')/(s+'.npz')
                with np.load(file) as prev:
                    if not all(np.array_equal(data[a],prev[a]) for a in ('keys','hashes')):
                        raise ValueError('Cambiaron los vídeos')
                    series=prev['x']
            else:
                series=data[view]
            estimates,_=predict(models(z,view),series)
            for k,values in zip(keys,estimates.T,strict=True):
                results[k][view+'Raw']=float(values.mean())
                if view=='x':
                    results[k]['spread']=float(values.std())
                if 'dual' in results[k]:
                    results[k][view]=float(values.mean())
    if any('dual' in p and 'x' not in p for p in results.values()):
        raise ValueError('Lectura sin secuencia')
    return results


def labeled(src,s,predictions):
    labels=read(src/s/'truth.jsonl',count(s))
    if predictions.keys()!=labels.keys():
        raise ValueError('Banco incompleto')
    for k,r in labels.items():
        if r['hash']!=predictions[k]['hash'] or sha256((src/s/'clips'/(k+'.mp4')).read_bytes()).hexdigest()!=r['hash']:
            raise ValueError('Se alteró un video')
        r['p']=predictions[k]
    return list(labels.values())


def robust(rows,inputs):
    use=[r for r in rows if not r['control'] and 'dual' in r['p']]
    x=np.array([[1.]+[r['p'][k] for k in inputs] for r in use])
    t=np.array([r['cfg']['t90'] for r in use])
    # Pérdida suavizada en segundos, penalización pequeña hacia suma uno.
    def loss(b):
        return np.sqrt((x@b-t)**2+.15**2).mean()+.015*(1-b[1:].sum())**2
    start=[0.]+[1/len(inputs)]*len(inputs)
    answer=minimize(loss,start,method='L-BFGS-B',bounds=[(-.8,.8)]+[(0.,1.3)]*len(inputs))
    if not answer.success:
        raise RuntimeError(answer.message)
    return answer.x.tolist()


def model(rows):
    return {name:robust(rows,inputs) for name,inputs in INPUTS.items()}


def decision(p,params):
    if 'dual' in p:
        for name,inputs in INPUTS.items():
            b=params['mix'][name]
            p[name]=max(.05,float(b[0]+np.dot(b[1:],[p[k] for k in inputs])))
        p['scale']=.30+p['spread']+.15*abs(p['x']-p['dual'])
        p['expanded']=p['combined']
    elif (p.get('old') is None and p.get('amplitude',False) and p.get('support',0)>params.get('limit',1.)
          and p.get('score',0)>params.get('temporal',1.) and p.get('chromatic',0)>params.get('color',1.)):
        values=[p['xRaw'],p['priorRaw'],p['net']]
        if max(values)-min(values)<.50:
            p['expanded']=float(np.mean(values))
    return p


def bounds(p,params):
    if 'combined' not in p:
        return None,None
    r=params['factor']*p['scale']
    return max(0,p['combined']-r),p['combined']+r


def save_preds(path,preds):
    with path.open('x') as f:
        for p in preds.values():
            print(json.dumps(p,allow_nan=False),file=f)


def fit(z,w):
    banks={s:labeled(w,s,features(z,w,s)) for s in DEV}
    model_info={}
    for s,rows in banks.items():
        mix=model([v for k,other in banks.items() if k!=s for v in other])
        for r in rows:
            decision(r['p'],dict(mix=mix))
        model_info[s]={k:performance(rows,k) for k in ARMS[:-1]+['physical']}
        print(s,[(k,v['hits'],v['mae']) for k,v in model_info[s].items()])
    dev=sum(banks.values(),[])
    params=dict(mix=model(dev),development=model_info)
    margin=labeled(z,'margen',features(z,w,'margen'))
    for r in margin:
        decision(r['p'],params)
    ratios=sorted(abs(r['p']['combined']-r['cfg']['t90'])/r['p']['scale'] for r in margin
                  if not r['control'] and 'combined' in r['p'])
    rank=math.ceil(.9*(len(ratios)+1))
    negative=[r['p']['support'] for r in margin if r['control'] and 'support' in r['p']]
    if rank>len(ratios) or len(negative)<100:
        raise ValueError('Calibración insuficiente')
    params.update(n=len(ratios),rank=rank,factor=ratios[rank-1],limit=max(negative),controls=len(negative),
                  temporal=joblib.load(w/'contraste.joblib')[1],color=joblib.load(w/'cromatico.joblib')[1])
    print(params['mix'],params['n'],params['limit'])
    (z/'mezcla.json').write_text(json.dumps(params,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    torch.set_num_threads(3)
    z,w=map(Path,sys.argv[1:3])
    task=sys.argv[3]
    if task=='fit':
        fit(z,w)
    else:
        params=json.loads((z/'mezcla.json').read_text())
        data=features(z,w,task)
        for p in data.values():
            decision(p,params)
        save_preds(z/task/'pred27.jsonl',data)
