"""Candidata conservadora y experimento de recuperación. No accede a los rótulos de prueba."""
from pathlib import Path
import json
import sys
import numpy as np
import torch
from red26 import load,predict,TIMES
from evaluar26 import read,COUNTS

SEEDS = (2601,2602,2603)


def bundle(root):
    return [load(root/f'red-{seed}.pt') for seed in SEEDS]


def gate_features(o,est,heads):
    from evidencia24 import evidence
    earlier = evidence(o)
    if earlier is None:
        return None
    b = heads[:,1]
    z = heads[:,0]
    amp = [np.mean(v[s:s+10]) for v in [b,z] for s in [0,12,24,36,50]]
    info = [float(o['vote']),est.mean(),est.std(),np.max(b),np.max(z),
            np.mean(np.abs(np.diff(b))),np.mean(np.abs(np.diff(z)))]
    return np.r_[info,amp,earlier]


def infer(x,models,free=None):
    votes,curves = predict(models,x)
    longer,_ = predict(models,x,1.20)
    times = votes.mean(axis=0)
    dispersions = votes.std(axis=0)
    y = {}
    if free is not None:
        y['independent'] = predict([free],x)[0][0]
    results = []
    for j,t in enumerate(times):
        results.append(dict(net=float(t),single=float(votes[0,j]),spread=float(dispersions[j]),stretch=float(longer[:,j].mean()),
                            curve=curves[j].round(5).tolist(),**{k:float(v[j]) for k,v in y.items()}))
    return results,votes,curves


def combine(result,old,score=None,limit=1.):
    # Anclar el 30 % de la cifra en el método previo. Si éste se abstiene
    # no se genera cifra primaria, incluso si la red produce una duración.
    row = dict(old=old)
    if not result:
        return row
    row.update(result)
    if old is not None:
        row['value'] = .70*result['net']+.30*old
        row['scale'] = .35+result['spread']+.25*abs(result['net']-old)
        row['extended'] = row['value']
    elif score is not None and score>limit:
        row['extended'] = result['net']
    if score is not None:
        row['score'] = score
    return row


def gate_data(root,split,models):
    with np.load(root/(split+'.npz')) as data:
        keys = data['keys'].tolist()
        hashes = data['hashes'].tolist()
        x = data['x']
    results,votes,curves = infer(x,models)
    features = []
    for i,k in enumerate(keys):
        with np.load(root/split/'cache'/(k+'.npz')) as f:
            o = dict(f)
        if str(o['digest'])!=hashes[i]:
            raise ValueError(k)
        feat = gate_features(o,votes[:,i],curves[i])
        if feat is not None:
            features.append((k,hashes[i],feat))
    return features


def train_gate(root):
    import joblib
    from sklearn.ensemble import ExtraTreesClassifier
    models = bundle(root)
    train = gate_data(root,'contraste',models)
    truth = read(root/'contraste/truth.jsonl',576)
    if any(truth[k]['hash']!=h for k,h,_ in train):
        raise ValueError('Huella de entrenamiento')
    gate = ExtraTreesClassifier(n_estimators=256,min_samples_leaf=3,max_features=.25,
                                random_state=26037,n_jobs=4)
    gate.fit([v for _,_,v in train],[not truth[k]['control'] for k,_,_ in train])
    gate.n_jobs = 1
    negative = gate_data(root,'umbral',models)
    truth = read(root/'umbral/truth.jsonl',360)
    if any(truth[k]['hash']!=h or not truth[k]['control'] for k,h,_ in negative):
        raise ValueError('Cohorte no nula')
    limit = float(gate.predict_proba([v for _,_,v in negative])[:,1].max())
    joblib.dump((gate,limit),root/'contraste.joblib')
    print('Entrenamiento, nulos y máximo',len(train),len(negative),limit)


def run(root,split,use_gate=True):
    import joblib
    models = bundle(root)
    free = load(root/'red-2601-libre.pt')
    old = read(root/split/'anterior.jsonl',COUNTS[split][1])
    with np.load(root/(split+'.npz')) as data:
        keys,hashes = data['keys'].tolist(),data['hashes'].tolist()
        results,votes,curves = infer(data['x'],models,free)
    scores,limit = {},1.
    if use_gate:
        gate,limit = joblib.load(root/'contraste.joblib')
        features = {}
        for i,k in enumerate(keys):
            with np.load(root/split/'cache'/(k+'.npz')) as f:
                feat = gate_features(dict(f),votes[:,i],curves[i])
            if feat is not None:
                features[k] = feat
        scores = dict(zip(features,map(float,gate.predict_proba(list(features.values()))[:,1])))
    net = dict(zip(keys,results))
    if any(old[k]['hash']!=h for k,h in zip(keys,hashes)):
        raise ValueError('Huella entre métodos')
    with (root/split/'pred.jsonl').open('x') as out:
        for key,ref in old.items():
            row = combine(net.get(key),ref['old'],scores.get(key),limit)
            print(json.dumps(dict(key=key,hash=ref['hash'],**row),allow_nan=False),file=out)


if __name__=='__main__':
    torch.set_num_threads(4)
    w = Path(sys.argv[1])
    for task in sys.argv[2:]:
        if task=='train':
            train_gate(w)
        else:
            run(w,task)
