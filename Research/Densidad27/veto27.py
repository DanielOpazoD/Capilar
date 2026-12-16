"""Veto de una lectura bajo luz localizada. No recupera descartes ni altera tiempos."""
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys
import joblib
import numpy as np
from scipy.special import expit
from sklearn.ensemble import ExtraTreesClassifier,HistGradientBoostingClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from evaluar26 import read,performance,bootstrap,group_by_scene
import focos27,escenas27

SETS={**escenas27.SETS,**focos27.SETS}
POLICIES={'cauto':.02,'estricto':.10}


def load(z,s,training=False):
    _,n,m=SETS[s]
    folder=z/s
    rows=read(folder/'truth.jsonl',n*m)
    if not training:
        preds=read(folder/'pred27.jsonl',n*m)
    for k,r in rows.items():
        if sha256((folder/'clips'/(k+'.mp4')).read_bytes()).hexdigest()!=r['hash']:
            raise ValueError('Video alterado')
        if not training:
            r['p']=preds[k]
            if preds[k]['hash']!=r['hash']:
                raise ValueError('Predicción de otro video')
    with np.load(z/(s+'-fuente.npz')) as f:
        keys=f['keys'].tolist()
        if len(keys)!=len(set(keys)) or any(rows[k]['hash']!=h for k,h in zip(keys,f['hashes'],strict=True)):
            raise ValueError('Datos de color inconsistentes')
        x=f['x']
    if x.shape!=(len(keys),472) or not np.isfinite(x).all():
        raise ValueError('Vectores de luz incorrectos')
    if training:
        return x,np.array([not rows[k]['control'] for k in keys])
    if {k for k,p in preds.items() if 'combined' in p}-set(keys):
        raise ValueError('Lectura sin comprobación óptica')
    return rows,keys,x


def score(models,x):
    forest,boost,svm=models
    return (forest.predict_proba(x)[:,1]+boost.predict_proba(x)[:,1]+expit(2*svm.decision_function(x)))/3


def allowed(estimate,confidence,limit):
    return estimate if estimate is not None and confidence is not None and confidence>=limit else None


def fit(z):
    x,y=[np.concatenate(t) for t in zip(load(z,'estudio',True),load(z,'focos',True))]
    models=[ExtraTreesClassifier(n_estimators=384,max_features=.16,min_samples_leaf=3,
                                 class_weight='balanced',random_state=27206,n_jobs=3),
            HistGradientBoostingClassifier(max_iter=130,max_leaf_nodes=12,learning_rate=.065,
                                           class_weight='balanced',l2_regularization=2.,random_state=27207),
            make_pipeline(StandardScaler(),SVC(C=4.,class_weight='balanced'))]
    for model in models:
        model.fit(x,y)
    models[0].n_jobs=1
    rows,keys,x=load(z,'umbral')
    scores=score(models,x)
    p=[v for k,v in zip(keys,scores,strict=True) if not rows[k]['control'] and 'combined' in rows[k]['p']]
    if len(p)<100:
        raise ValueError('Insuficientes señales de calibración')
    cuts={k:float(np.quantile(p,a)) for k,a in POLICIES.items()}
    info=dict(train=len(y),signals=int(sum(y)),controls=int(sum(~y)),calibration=len(p),cuts=cuts)
    with (z/'fuente.joblib').open('xb') as f:
        joblib.dump((models,info),f)
    print(info)


def check(z,w):
    seeds=set()
    noise=set()
    for index in w.glob('*/truth.jsonl'):
        seeds.update(json.loads(line)['cfg']['seed'] for line in index.open())
    for s,(_,n,m) in SETS.items():
        rows=list(read(z/s/'truth.jsonl',n*m).values())
        a={r['cfg']['seed'] for r in rows}
        b={r['noiseSeed'] for r in rows}
        if len(a)!=n or len(b)!=n*m or seeds&a or noise&b:
            raise ValueError('Repetición de escena o ruido')
        seeds.update(a)
        noise.update(b)
        if s in focos27.SETS:
            groups=group_by_scene(rows)
            if len(groups)!=n:
                raise ValueError('Cantidad de grupos incorrecta')
            for g in groups:
                if len(g)!=m or any(g['foco'][k]!=g['nulo'][k] for k in
                        ('cfg','camera','source','gloss','tilt','tint','widths','offset','amount','power','truthXY')):
                    raise ValueError('Pareja alterada')


def summary(rows,s):
    def table(rs):
        return {k:performance(rs,k) for k in ['dual','combined',*POLICIES]}
    def by(f):
        return {str(k):table([r for r in rows if f(r)==k]) for k in sorted({f(r) for r in rows})}
    groups=group_by_scene(rows)
    out=dict(total=table(rows),variant=by(lambda r:r['variant']),glove=by(lambda r:r['cfg']['glove']),
             neighbor=by(lambda r:r['cfg']['neighbor']),camera=by(lambda r:r['camera']),
             change={k:bootstrap(groups,'combined',k) for k in POLICIES})
    if s=='reto':
        out.update(shift=by(lambda r:r['outside']),same=by(lambda r:r['matched']))
    return out


def evaluate(z,w,out):
    check(z,w)
    models,report=joblib.load(z/'fuente.joblib')
    cuts=report['cuts']
    with (out/'Focos.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f)
        writer.writerow(['serie','escena','variante','id','control','T90_simulado_s','tiempo27_s','indice',
                         'tiempo27B_s','tiempo_estricto_s','sha256'])
        for s in ['reto','examen','interferencia']:
            rows,keys,x=load(z,s)
            values=dict(zip(keys,score(models,x),strict=True))
            for k,r in rows.items():
                p=r['p']
                for name,cut in cuts.items():
                    p[name]=allowed(p.get('combined'),values.get(k),cut)
                writer.writerow([s,r['group']+1,r['variant'],k,int(r['control']),
                                 None if r['control'] else r['cfg']['t90'],p.get('combined'),values.get(k),
                                 p['cauto'],p['estricto'],r['hash']])
            report[s]=summary(list(rows.values()),s)
            print(s,report[s]['total'],report[s]['change'])
    (out/'Focos.json').write_text(json.dumps(report,indent=2,allow_nan=False,ensure_ascii=False)+'\n')


if __name__=='__main__':
    z=Path(sys.argv[1])
    if sys.argv[2]=='fit':
        fit(z)
    else:
        evaluate(z,Path(sys.argv[2]),Path(sys.argv[3]))
