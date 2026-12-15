"""Solo se entrena con datos sintéticos de desarrollo previos. No se leen los lotes de prueba."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from sklearn.ensemble import (GradientBoostingClassifier,GradientBoostingRegressor,
                              ExtraTreesClassifier,RandomForestClassifier)

from datos import training,reference,visible,outside,records,require,diagnosis
from selector import vector,evaluate,tree_sum


def export(reg):
    forest=isinstance(reg,(ExtraTreesClassifier,RandomForestClassifier))
    if forest:
        init=0.
        trees=reg.estimators_
    else:
        trees=reg.estimators_.ravel()
        init=float(reg._raw_predict_init(np.zeros((1,reg.n_features_in_),dtype=np.float32))[0,0])
    packed=[]
    for est in trees:
        t=est.tree_
        nodes=[]
        for i in range(t.node_count):
            if t.children_left[i]<0:
                if forest:
                    values=t.value[i,0]
                    number=values[1]/values.sum()/len(trees)
                else:number=reg.learning_rate*t.value[i,0,0]
                nodes.append([-1,0,0,0,float(number)])
            else:nodes.append([int(t.feature[i]),float(t.threshold[i]),int(t.children_left[i]),int(t.children_right[i]),0])
        packed.append(nodes)
    return dict(offset=init,trees=packed)


def fit(rows):
    X,y,seed=[],[],[]
    for row in rows:
        label,raw=row['lab'],row['obs']
        x=vector(raw)
        if x is None:continue
        require(label['registro']=='completo','Se esperaba recuperación completa')
        at=reference(label)
        c=raw['seconds']
        y.append(max(abs(c-at),abs(visible(c)-at))/max(.15,.05*at))
        X.append(x)
        seed.append(int(label['seed']))
    counts=Counter(seed)
    w=np.array([1/counts[i] for i in seed])
    X=np.array(X,dtype=np.float32)
    y=np.array(y)
    model=dict(schema=1,count=X.shape[1])
    for name,est in [
        ('accuracy',GradientBoostingClassifier(n_estimators=130,max_depth=3,learning_rate=.05,min_samples_leaf=10,random_state=7)),
        ('error',GradientBoostingRegressor(n_estimators=120,max_depth=2,learning_rate=.06,min_samples_leaf=12,random_state=7)),
        ('extra',ExtraTreesClassifier(n_estimators=96,max_depth=10,min_samples_leaf=4,random_state=17)),
        ('forest',RandomForestClassifier(n_estimators=96,min_samples_leaf=4,max_depth=11,random_state=17))]:
        est.fit(X,np.minimum(y,2) if name=='error' else y<=1,sample_weight=w)
        m=export(est)
        expected=est.predict(X) if name=='error' else est.decision_function(X) if name=='accuracy' else est.predict_proba(X)[:,1]
        pred=np.array([tree_sum(m,row) for row in X.tolist()])
        require(np.max(abs(expected-pred))<1e-9,'El modelo exportado difiere de scikit-learn')
        if name in ('extra','forest'):
            model.setdefault('forests',dict(offset=0.,trees=[]))['trees'].extend(m['trees'])
        else:model[name]=m
    return model,dict(lecturas=len(X),semillas=len(counts),positivas=int(np.sum(y<=1)))


def explore(model,rows):
    selected=[]
    for a in rows:
        r,l=a['obs'],a['lab']
        output=evaluate(model,r)
        if output is None:continue
        reason,s=output
        ok=(l['registro']=='completo' and not outside(r['seconds'],reference(l)))
        error=abs(visible(r['seconds'])-reference(l)) if l['registro']=='completo' else None
        selected.append((a['origen'],reason,s,ok,error))
    return selected


def train(root):
    train,dev=training()
    model,meta=fit(train)
    pilot=list(records(root,'piloto'))
    selected=explore(model,dev+pilot)
    meta['diagnostico']=diagnosis(dev)
    for g in ('prueba','replica','largas','reflejos','piloto'):
        q=sorted([(round(s,4),b,round(err,4) if err else err,k) for o,k,s,b,err in selected if o==g],reverse=True)
        print(g,len(q),q[:6])
        print('errores', [i for i in q if not i[1]][:2])
    model['threshold']=dict(cruce_y_ajuste=.75,color_repetido=.85)
    data=(json.dumps(model,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    meta['sha256']=hashlib.sha256(data).hexdigest()
    (root/'PointSupport.json').write_bytes(data)
    (root/'ajuste.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in meta.items() if k!='diagnostico'})


if __name__=='__main__':train(Path(sys.argv[1]))
