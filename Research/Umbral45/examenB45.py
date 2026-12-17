"""Evaluación fuera de desarrollo de las variantes B y C, solo en la réplica gradual."""
from hashlib import sha256
import json
import numpy as np
from examen45 import HERE,ROOT,check,prior_seq,observations,save,metrics,compare,score,previous
from analizarB45 import predict,config,read_model
from pausa45 import rank,evidence,regress
from politica45 import DONE,UNKNOWN


def fingerprint():
    check()
    for file,folder in [('pausa45.sha256',ROOT),('codigoB45.sha256',HERE)]:
        for line in (HERE/file).read_text().splitlines():
            digest,path = line.split()
            assert sha256((folder/path).read_bytes()).hexdigest()==digest


def isolated(e,r):
    step = dict(at=e['at'] if e else 39,reason=e['branch'] if e else 'sin confirmación',
                event=e,state=DONE if e else UNKNOWN)
    return score(r,[step])


def controls(p,visits,models):
    e = p['45']['value']
    if not e:
        return {}
    out = {}
    v = next((h for h in visits if h['at']==e['at']),None)
    for k,m in models.items():
        t = e['t90']
        if v and e['t90']>5. and v['t']>=5. and abs(v['t']-t)<=2.:
            x = evidence(v,visits)
            features = {'tiempo':x[:2],'color':x[2:],'optica':x}[k]
            delta = regress(features,m)
            a = .1*t+.9*(v['t']+float(delta.mean()))
            adjusted = float(np.clip(a,max(4.50,t-3.),min(t+6.,v['end']-.5)))
            if 4.50<=adjusted<v['end']:
                t = adjusted
        out[k] = t
    assert abs(out['optica']-p['45B']['value']['t90'])<1.e-6
    return out


def evaluate():
    name = 'gradual'
    models = {}
    for k in ('tiempo','color','optica'):
        with np.load(ROOT/('modeloB_'+k+'.npz'),allow_pickle=False) as f:
            models[k] = dict(f)
    model = read_model()
    rows = json.loads((ROOT/name/'resultados.json').read_text())
    for r in rows:
        inp = json.loads((ROOT/name/'entradas'/(r['key']+'.json')).read_text())
        seq = prior_seq(name,r)
        path = list(previous(seq,inp['w'],inp['rest'],config()['previous']))
        views = observations(seq,inp)
        es = predict(path,views,inp['m'])
        p = r['predictions']
        assert es['45']==p['45']['value']
        for k in ('45B','45C'):
            p[k] = isolated(es[k],r)
        assert all(p['45'][k]==p['45B'][k] for k in ('fp','ok','early','late'))
        r['controls'] = controls(p,views,models)
        for h,v in zip(r['evidence'],views,strict=True):
            assert v['at']==h['at']
            h['contrast'] = rank(v,model)
    return rows


if __name__=='__main__':
    fingerprint()
    rows = evaluate()
    save(ROOT/'gradual'/'variante.json',rows)
    for k in ('44','45','45B','45C'):
        x = metrics(rows,k)
        print(k,*(x[n] for n in ('positive','accepted','hits','fp','early','mae','wait')),flush=True)
