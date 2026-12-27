"""Predicción experimental independiente y comparación con el cruce observado."""
from pathlib import Path
import numpy as np
import csv,sys,os
from sklearn.ensemble import ExtraTreesRegressor, ExtraTreesClassifier, HistGradientBoostingClassifier, HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
threadpool_limits(1)
DEV=['r20','segunda','r21','replica','4031000041','4041000041','r19']

def location(name):
    return Path('..')/({'r20':'r20','r21':'r21','segunda':'r20/segunda','r19':'r19'}.get(name,'r21/'+name)) if name in DEV else Path(name)
def read(name,fmt='original'):
    group='diversa' if name=='r19' else 'original'
    if name=='r19':fmt=group
    d=np.load(Path('data')/name/(fmt+'.npz'))
    labels=list(csv.DictReader(open(location(name)/'build'/(group+'.csv'))))
    labels=labels[::1 if fmt==group else 4]
    if [l['id'] for l in labels]!=d['ids'].tolist():raise ValueError('Archivos no alineados')
    return dict(x=d['x'],info=d['info'],keys=d['keys'],labels=labels,
                kind=np.array([r['registro'] for r in labels]),
                y=np.array([float(r['t90_visible'] or 0) for r in labels]))
def combine(groups):
    assert all(np.array_equal(g['keys'],groups[0]['keys']) for g in groups)
    return dict(keys=groups[0]['keys'],**{k:np.concatenate([a[k] for a in groups]) for k in ('x','info','kind','y')})
def anchor(a):
    x=dict(zip(a['keys'],a['x'].T))
    return np.median([x[k] for k in ('g13','local13','op13','bg13','zonas13')],axis=0)
def train(a):
    good=a['info'][:,0]>0
    pos=good&(a['kind']=='completo')
    allok=good&(a['kind']!='corte')
    X,y=a['x'],a['y']
    valid=allok & (a['kind']=='completo')
    common=dict(max_iter=140,max_leaf_nodes=11,learning_rate=.07,l2_regularization=1.5,random_state=224)
    forests=dict(n_estimators=140,max_features=.65,min_samples_leaf=3,n_jobs=2,random_state=225)
    return [HistGradientBoostingClassifier(**common).fit(X[allok],valid[allok]),
            ExtraTreesClassifier(**forests).fit(X[allok],valid[allok]),
            HistGradientBoostingRegressor(**common,loss='absolute_error').fit(X[pos],y[pos]-anchor(a)[pos]),
            ExtraTreesRegressor(**forests).fit(X[pos],y[pos])]
def predict(models,a):
    h,e,u,w=models
    X=a['x']
    p=h.predict_proba(X)[:,1]
    f=e.predict_proba(X)[:,1]
    ref=anchor(a)
    g=u.predict(X)+ref
    t=w.predict(X)
    sd=np.std([m.predict(X) for m in w.estimators_],axis=0)
    return np.stack([p,f,ref,g,t,sd],axis=1)

def check(a,b):
    pred=predict(train(a),b);p,f,c,g,t,sd=pred.T
    pos=b['kind']=='completo'; neg=b['kind']=='control'
    print('Completos, controles',sum(pos),sum(neg))
    for k,v in [('cruce',c),('directo',t),('residuo',g),('mixto',.5*g+.5*t)]:
        e=abs(v-b['y'])
        print(k,sum(e[pos]<.5),np.round(np.quantile(e[pos],[.5,.9,.95]),3))
    err=abs(.5*g+.5*t-b['y'])
    for pf in [.7,.9,.96,.98,.99]:
        z=(p>.97)&(f>=pf)&(b['info'][:,0]>0)
        print('control',pf,sum(z&neg),sum(z&pos),sum(z&pos&(err<.5)))
    for q in [.3,.5,.7,1,2]:
        z=(p>.97)&(f>.8)&(sd<q)&pos
        print('sd',q,sum(z),sum(z&(err<.5)))
    print('falsos',[(b['labels'][i]['scene'],round(p[i],3),round(f[i],3)) for i in np.where(neg&(f>.75)&(p>.8))[0]][:12])
if __name__=='__main__':
    check(combine([read(g) for g in sys.argv[1:-1]]),read(sys.argv[-1]))
