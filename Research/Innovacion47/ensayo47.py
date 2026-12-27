"""Réplica de medición y validación del avance exclusivamente contra el simulador."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
import os,json
import numpy as np
import torch
from banco47 import ROOT,HERE,save,curve,seal
from banco45 import load_track
from replica47 import REPLICA as FOLDER,IDS
from examen47 import check,study,work,ARMS,isolated
from auditar47 import agreement,read_trace
from seguimiento47 import packet,predict,predict_advance
from resumen47 import scores,paired

def examine(key):
    # La predicción recibe solo señales disponibles en la toma.
    events,color = work((FOLDER,key))
    s = packet(load_track(FOLDER/'estable'/(key+'.npz')),39.95)
    out = predict_advance(s,predict(s))
    save(FOLDER/'avance'/(key+'.json'),out)
    return events,color,out

def assess(r,forecast):
    # La verdad latente entra una sola vez, después de fijar la trayectoria.
    if not forecast:
        return {}
    t = np.array([u['at'] for u in forecast])
    cross = r['start']+r['T'] if r['T'] is not None else np.inf
    result = {}
    for h in (1,2,4):
        pred = [u['future'][str(h)] for u in forecast]
        assert all(v['due']==k+h for k,v in zip(t,pred,strict=True))
        change = 100.*(curve(t-r['start'],r)-curve(t+h-r['start'],r))
        event = (t<cross)&(t+h>=cross)
        points = np.array([v['points'] for v in pred])
        risk = np.array([v['crossing'] for v in pred])
        assert np.isfinite(points).all() and np.isfinite(risk).all()
        assert points.min()>=0 and points.max()<=100. and risk.min()>=0 and risk.max()<=1.+1.e-6
        errors = np.column_stack((abs(change),abs(change-points[:,1]),abs(change-points[:,0]),
                             event.astype(float),(event-risk[:,1])**2,(event-risk[:,0])**2,event))
        for mode,mask in [('total',t+h<40.),('antes',(t+h<40.)&(t<cross)),
                          ('avance',(t+h<40.)&(change>1.))]:
            if mask.any():
                result[f'{mode}_{h}'] = dict(n=int(mask.sum()),means=errors[mask].mean(0).tolist())
    return result

def report(rows):
    result = {}
    for key in sorted({k for r in rows for k in r['advance']}):
        valid = [r for r in rows if key in r['advance']]
        ids = sorted({r['seed'] for r in valid})
        # La unidad de ponderación es el video. La unidad de remuestreo es la mano.
        hands = np.zeros((len(ids),8))
        for r in valid:
            hands[ids.index(r['seed'])] += [*r['advance'][key]['means'],1.]
        x = hands.sum(0)
        u = x[:-1]/x[-1]
        rng = np.random.default_rng(470911)
        draws = rng.multinomial(len(ids),np.full(len(ids),1./len(ids)),size=5000)@hands
        value = draws[:,:-1]/draws[:,-1:]
        dif = value[:,[2,2,5,5]]-value[:,[0,1,3,4]]
        result[key] = dict(videos=len(valid),hands=len(ids),steps=sum(r['advance'][key]['n'] for r in valid),
                    mae=u[:3].tolist(),brier=u[3:6].tolist(),rate=float(u[6]),
                    ci=np.quantile(dif,[.025,.975],axis=0).T.tolist())
    return result

def equality(rmap):
    pairs = json.loads((FOLDER/'pixeles.json').read_text())
    assert len(pairs)==240
    steps = 0
    for pair in pairs:
        a,b = [rmap[pair[k]] for k in ('first','second')]
        end = pair['end']
        for folder in ('trazas','avance'):
            def early(r):
                trace = json.loads((FOLDER/folder/(r['key']+'.json')).read_text())
                return [q for q in trace if q['at']<=end]
            p,q = early(a),early(b)
            assert agreement(p,q)
            if folder=='avance':
                steps += len(p)
        for k in ('47','47B'):
            values = [r['predictions'][k]['value'] for r in (a,b)]
            assert agreement(*[v if v and v['at']<=end else None for v in values])
    return dict(pairs=len(pairs),frames=sum(x['n'] for x in pairs),steps=steps)

def evaluate():
    check()
    for line in (HERE/'replica.sha256').read_text().splitlines():
        digest,name = line.split()
        assert sha256((HERE/name).read_bytes()).hexdigest()==digest
    stamp = json.loads((FOLDER/'sellos.json').read_text())
    assert stamp==dict(prior=seal(),generator=sha256((HERE/'replica47.py').read_bytes()).hexdigest(),
                       original=sha256((HERE/'banco47.py').read_bytes()).hexdigest())
    for name in ('curso','desarrollo'):
        with np.load(ROOT/(name+'.npz'),allow_pickle=False) as d:
            assert not set(d['g'])&set(IDS)
    for k in ('trazas','avance'):
        (FOLDER/k).mkdir(exist_ok=True)
    records = list(study(FOLDER,IDS))
    assert len(records)==384
    with ProcessPoolExecutor(int(os.getenv('NCPU','8'))) as pool:
        out = list(pool.map(examine,[r['key'] for r in records],chunksize=4))
    for r,(ev,quality,f) in zip(records,out,strict=True):
        r['forecast_metrics'] = quality
        r['predictions'] = {k:isolated(ev[k],r) for k in ARMS}
        r['advance'] = assess(r,f)
    save(FOLDER/'resultados.json',records)
    audit = equality({r['key']:r for r in records})
    stats = scores(records)
    stats.update(advance=report(records),pairs=paired(records),same=audit)
    save(FOLDER/'resumen.json',stats)
    print(audit,stats['advance']['antes_4'],stats['differences']['47'],flush=True)

if __name__=='__main__':
    evaluate()
