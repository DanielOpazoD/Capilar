"""Estimador de error aprendido fuera de lote. Calibración aparte de desarrollo."""
import numpy as np
from pathlib import Path
from modelo import read,combine,train,predict,HistGradientBoostingRegressor
import math
TRAIN=('r20','segunda','r21','replica','4031000041')
CAL='4041000041'

def anatomy(z):
    if 'c' not in z:return 100
    base=np.median(z['c'][-12:],axis=0)
    d=base[:5].mean(axis=0)-base[6]
    return d[0]-d[2]

def nail_scores(name,fmt='original'):
    if name=='r19':fmt='diversa'
    return np.array([anatomy(dict(np.load(p))) for p in sorted((Path('traces')/name/fmt).glob('*.npz'))])

def values(a,raw):
    p,f,c,g,t,sd=raw.T
    x=dict(zip(a['keys'],a['x'].T))
    shape=np.median([x['forma'+str(i)+'_tiempo'] for i in range(3)],axis=0)
    return .50*t+.35*g+.15*shape

def screen(a,raw,nails):
    p,f,c,g,t,sd=raw.T
    x=dict(zip(a['keys'],a['x'].T))
    m=values(a,raw)
    # Requiere seguimiento suficiente y una sola oclusión dominante.
    return ((a['info'][:,0]>=np.maximum(10,m+1.5))&(x['ganancia']>=3.5)&(x['contacto']>=5)&
            (x['oculta']<=.75)&(x["vecino"]<=.5)&(x["contacto"]*x["vecino"]<=18)&(nails<8)&(x['tempranorojo']<=.51)&
            (x['tempranorojo']>=-.18)&(x['tempranoazul']<.98)&
            ((x['tempranoazul']<=.82)|((x['g0']-x['oculta']<.36)&(x['tempranorojo']<.40)))&
            (p>=.92)&(f>=.68)&(m>=.4)&(m<=11))

def reliability(a,raw):
    p,f,c,g,t,sd=raw.T
    x=dict(zip(a['keys'],a['x'].T))
    m=values(a,raw)
    form=np.array([x['forma'+str(i)+'_tiempo']for i in range(3)]).T
    return np.column_stack([raw,abs(t-g),abs(t-c),abs(c-g),abs(form-m[:,None]),np.ptp(form,axis=1),a['x']])

def train_error(a,raw):
    pos=(a['kind']=='completo')&(a['info'][:,0]>0)
    est=HistGradientBoostingRegressor(max_iter=105,min_samples_leaf=30,max_leaf_nodes=8,learning_rate=.06,
                  loss='squared_error',l2_regularization=4.,random_state=225)
    y=np.log(.04+np.abs(values(a,raw)-a['y']))
    return est.fit(reliability(a,raw)[pos],y[pos])

def scale(model,a,raw):
    local=np.maximum(.05,np.exp(model.predict(reliability(a,raw)))-.04)
    return np.sqrt(local*np.maximum(.04,raw[:,5]*.45))

def calibrate(a,raw,nails,model,coverage=.95):
    eligible=screen(a,raw,nails)&(a['kind']=='completo')
    scores=np.abs(values(a,raw)-a['y'])/scale(model,a,raw)
    ordered=np.sort(scores[eligible])
    idx=math.ceil(coverage*(len(ordered)+1))-1
    if idx>=len(ordered):raise ValueError('Calibración insuficiente')
    return float(ordered[idx]),len(ordered)

def study():
    sets=[read(g) for g in TRAIN]
    predictions=[]
    for i,k in enumerate(TRAIN):
        other=combine([v for j,v in enumerate(sets) if i!=j])
        predictions.append(predict(train(other),sets[i]))
    return fit(sets,predictions)

def fit(sets,predictions):
    a=combine(sets)
    error=train_error(a,np.vstack(predictions))
    return train(a),error,a['keys']

if __name__=='__main__':
    import joblib
    models,error,keys=study()
    a=read(CAL)
    raw=predict(models,a)
    k,n=calibrate(a,raw,nail_scores(CAL),error)
    joblib.dump((models,error,k,keys),'motor.joblib',compress=3)
    print('Calibración',k,n)
