"""Riesgo de error del cruce previo. El tiempo nunca se sustituye por una predicción."""
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from datos import training,vector,export,ROOT,json

def fit():
    X,y=[],[]
    for _,c,x,t in training():
        if not 0.5<=c<=10 or x[21]!=1 or x[20]>=3:continue
        X.append(vector(dict(colorFeatures=x,seconds=c)))
        y.append(t is not None and max(abs(c-t),abs(round(c,2)-t))<.40)
    X=np.asarray(X,dtype=np.float32)
    model=GradientBoostingClassifier(n_estimators=145,learning_rate=.06,max_depth=3,
                                    min_samples_leaf=20,random_state=2001).fit(X,y)
    return model,X

if __name__=='__main__':
    model,X=fit()
    print('Entrenamiento',X.shape)
    (ROOT/'Resources/CrossingRisk.json').write_text(json.dumps(export(model,X),separators=(',',':'),allow_nan=False)+'\n')
