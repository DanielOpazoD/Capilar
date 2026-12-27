"""Intervalo asimétrico centrado en el cruce. Los árboles predicen el error logarítmico."""
from collections import Counter
import math
import numpy as np

from datos import describe,require

# La precisión de entrada coincide con la que usa scikit-learn para decidir una rama.
SETS={'tiempos':9,'calidad':31,'color':43}
MIN=.035


def fit(train,features,level=.075):
    from sklearn.ensemble import GradientBoostingRegressor
    counts=Counter(e.seed for e in train)
    weights=np.array([1/counts[e.seed] for e in train])
    x=np.array([e.x[:features] for e in train],dtype=np.float32)
    y=np.array([e.y for e in train])
    def ensemble(prob):
        reg=GradientBoostingRegressor(loss='quantile',alpha=prob,max_depth=2,
                n_estimators=80,learning_rate=.055,min_samples_leaf=16,random_state=1606)
        reg.fit(x,y,sample_weight=weights)
        trees=[]
        for base in reg.estimators_[:,0]:
            tree=base.tree_
            nodes=[]
            for j in range(tree.node_count):
                if tree.children_left[j]<0:
                    nodes.append([-1,0,0,0,float(reg.learning_rate*tree.value[j,0,0])])
                else:
                    nodes.append([int(tree.feature[j]),float(tree.threshold[j]),
                                  int(tree.children_left[j]),int(tree.children_right[j]),0])
            trees.append(nodes)
        return dict(offset=float(reg.init_.constant_[0][0]),trees=trees)
    return dict(schema=1,count=features,lower=ensemble(level),upper=ensemble(1-level))


def estimate(model,x):
    total=model['offset']
    for tree in model['trees']:
        i=0
        while tree[i][0]>=0:
            feature,threshold,left,right,_=tree[i]
            i=left if x[feature]<=threshold else right
        total+=tree[i][4]
    return total


def shape(model,s):
    x=np.asarray(s.x,dtype=np.float32).astype(float).tolist()
    return max(MIN,-estimate(model['lower'],x)),max(MIN,estimate(model['upper'],x))


def conformal(values,level):
    n=len(values)
    k=math.ceil((n+1)*level)
    require(1<=k<=n,'Calibración insuficiente')
    return sorted(values)[k-1]


def calibrate(model,rows,target=.96):
    require(len({s.seed for s in rows})==len(rows),'Calibración con variantes de una base')
    scores={True:[],False:[]}
    for s in rows:
        if s.x is None:continue
        a,b=shape(model,s)
        scores[s.stable].append(max(-s.y/a,s.y/b))
    model['stable']=conformal(scores[True],target)
    model['uncertain']=conformal(scores[False],target)
    return model


def interval(model,s):
    if s.x is None:return s.base
    a,b=shape(model,s)
    scale=model['stable' if s.stable else 'uncertain']
    frame=s.t*s.x[1]
    lo=max(0.,min(s.t-frame,s.t*math.exp(-a*scale)))
    hi=max(s.t+frame,s.t*math.exp(b*scale))
    return lo,hi


def assess(model,samples):
    return describe(samples,[interval(model,s) for s in samples])


def optics(train):
    """Indicador de parecido con el reflejo localizado, entrenado solo donde está anotado."""
    from sklearn.ensemble import GradientBoostingClassifier
    known=[s for s in train if s.lab.get('brillo') in ('fijo','ninguno')]
    counts=Counter(s.seed for s in known)
    x=np.array([s.x for s in known],dtype=np.float32)
    y=np.array([int(s.lab['brillo']=='fijo') for s in known])
    weights=np.array([1/counts[s.seed] for s in known])
    require(sum(y)>=12 and sum(1-y)>=30,'Faltan ejemplos de reflejo')
    # El umbral se calcula sobre el margen bruto. No se interpreta como probabilidad.
    reg=GradientBoostingClassifier(n_estimators=80,max_depth=2,min_samples_leaf=12,
                                   learning_rate=.075,init='zero',random_state=1606)
    reg.fit(x,y,sample_weight=weights)
    trees=[]
    for base in reg.estimators_[:,0]:
        tree=base.tree_
        trees.append([[-1,0,0,0,float(reg.learning_rate*tree.value[j,0,0])]
            if tree.children_left[j]<0 else [int(tree.feature[j]),float(tree.threshold[j]),
            int(tree.children_left[j]),int(tree.children_right[j]),0] for j in range(tree.node_count)])
    model=dict(offset=0.0,trees=trees)
    predictions=[estimate(model,row.astype(float).tolist()) for row in x]
    require(np.max(abs(reg.decision_function(x)-predictions))<1e-9,'Conversión del clasificador')
    return model


def light_score(classifier,s):
    return estimate(classifier,np.asarray(s.x,dtype=np.float32).astype(float).tolist())


def alarm(classifier,rows,alpha=.02):
    clean=[s for s in rows if s.x is not None and s.lab.get('brillo')=='ninguno']
    return conformal([light_score(classifier,s) for s in clean],1-alpha)


def forest(train,features,level=.075):
    """Cuantiles por hoja sobre árboles con partición aleatoria. El archivo usa el mismo intérprete."""
    from sklearn.ensemble import ExtraTreesRegressor
    counts=Counter(e.seed for e in train)
    weights=np.array([1/counts[e.seed] for e in train])
    x=np.array([e.x[:features] for e in train],dtype=np.float32)
    y=np.array([e.y for e in train])
    reg=ExtraTreesRegressor(n_estimators=48,max_depth=6,max_features=.70,
                min_samples_leaf=10,random_state=1606,n_jobs=1)
    reg.fit(x,np.stack([y,abs(y)],axis=1),sample_weight=weights)
    leaves=reg.apply(x)
    def ensemble(q):
        trees=[]
        for k,base in enumerate(reg.estimators_):
            tree=base.tree_
            nodes=[]
            for j in range(tree.node_count):
                if tree.children_left[j]<0:
                    loc=np.flatnonzero(leaves[:,k]==j)
                    order=loc[np.argsort(y[loc])]
                    c=np.cumsum(weights[order])
                    v=y[order[np.searchsorted(c,c[-1]*q)]]
                    nodes.append([-1,0,0,0,float(v/len(reg.estimators_))])
                else:
                    nodes.append([int(tree.feature[j]),float(tree.threshold[j]),
                                  int(tree.children_left[j]),int(tree.children_right[j]),0])
            trees.append(nodes)
        return dict(offset=0.,trees=trees)
    return dict(schema=1,count=features,lower=ensemble(level),upper=ensemble(1-level))


def infer(model,s):
    """Solo variables del análisis. No se usan las etiquetas de la simulación."""
    if not s.x:return None
    frame=s.t*s.x[1]
    if not (.5<=s.t<=10 and 1/37<=frame<=1/19):return None
    score=light_score(model['optics'],s)
    flag=score>model['threshold']
    result=dict(light=flag,score=score)
    if s.raw['state']=='no_alcanzada':return result
    lo,hi=interval(model,s)
    if flag:
        lo=min(lo,s.base[0])
        hi=max(hi,s.base[1])
    if hi>min(40,2*s.base[1]):return result
    return dict(result,lo=lo,hi=hi)
