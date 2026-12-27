"""Selector de fiabilidad. Solo usa los archivos sintéticos de desarrollo de 16 y 17."""
from pathlib import Path
import gzip, json, math
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier

ROOT = Path(__file__).resolve().parents[2]

def vector(r):
    x,c = r['colorFeatures'], r['seconds']
    return [*x,c,abs(x[7])*c,abs(x[12]),x[19]*c,x[14]*c,x[13]*c,
            x[0]*c,abs(x[10]),abs(x[11]),abs(x[24])*c,abs(x[25])*c,
            abs(x[17]),x[9]*c,x[42]*x[31]]

def fit():
    data = []
    for filename in ('Color16/historico.jsonl.gz','Cifras17/desarrollo16.jsonl.gz'):
        with gzip.open(ROOT/'Research'/filename,'rt') as stream:
            for row in map(json.loads,stream):
                l,r = row['lab'],row['obs']
                if r.get('state')!='estable' or not r.get('colorFeatures'):
                    continue
                c = r['seconds']
                if not .5<=c<=10: continue
                ok = False
                if l['registro']=='completo':
                    fps, release = float(l['fps']),float(l['release'])
                    target = float(l['t90']) + release - math.ceil(release*fps)/fps
                    # Reservar margen frente a pequeñas diferencias de decodificación.
                    ok = max(abs(c-target),abs(round(c,2)-target)) < .42
                data.append((vector(r),ok))
    X = np.array([v for v,_ in data],dtype=np.float32)
    y = np.array([b for _,b in data])
    model = GradientBoostingClassifier(n_estimators=110,learning_rate=.075,max_depth=3,
            min_samples_leaf=14,random_state=1901).fit(X,y)
    return model,X,y

def export(model,X):
    trees=[]
    for estimator in model.estimators_[:,0]:
        t=estimator.tree_
        trees.append([[-1,0,0,0,float(t.value[i,0,0])*model.learning_rate] if t.children_left[i]<0
                      else [int(t.feature[i]),float(t.threshold[i]),int(t.children_left[i]),
                            int(t.children_right[i]),0] for i in range(t.node_count)])
    return dict(schema=1,count=X.shape[1],model=dict(offset=float(model._raw_predict_init(X[:1])[0,0]),trees=trees))

if __name__=='__main__':
    model,X,y=fit()
    print('Filas, variables y aciertos de entrenamiento', X.shape, sum(y))
    (ROOT/'Resources/SourceRisk.json').write_text(json.dumps(export(model,X),separators=(',',':'),allow_nan=False)+'\n')
