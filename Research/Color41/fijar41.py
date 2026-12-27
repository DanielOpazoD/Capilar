"""Seleccionar en desarrollo y calibrar en otras manos, sin leer las pruebas de 41."""
import hashlib
import json
import sys
import numpy as np
from observar39 import save
from registros41 import training,bank,CAL
from politica41 import timeline,predictors,clock,ROOT,hashes,prior_config
from incertidumbre41 import optical_rows,calibrate_color,quantile_by_hand

DUMMY = dict(beta=None,temporal=dict(factor=1.),optical=dict(factor=1.))


def extract(data,rule):
    for r,seq in data:
        event = next((v['event'] for v in timeline(seq,dict(DUMMY,rule=rule)) if v['event']),None)
        if not event:
            continue
        x = next(x for x in seq if x['m']['tick']==event['at'])
        safe = bool(r['T'] and event['at']>=r['start']+r['T']-1.e-7)
        fold = int(hashlib.sha256(str(r['seed']).encode()).hexdigest()[:8],16)%5
        yield r,x,safe,fold


def learn(rows):
    # Una observación por clip. Menor peso a errores extremos. Regularizar todas las correcciones.
    pred = [predictors(x) for s,x,ok,g in rows if ok]
    y = np.array([s['T'] for s,x,ok,g in rows if ok])-np.array([p for p,z in pred])
    a = np.stack([z for p,z in pred])
    w = np.ones(len(y))
    for i in range(12):
        b = np.linalg.solve((a.T*w)@a+15.*np.eye(a.shape[1]),(a.T*w)@y)
        w = .90/np.maximum(.90,abs(a@b-y))
    return b.tolist()


def report(rows,correction):
    errors,primary = [],[]
    for split in range(5):
        beta = learn([r for r in rows if r[3]!=split]) if correction else None
        for s,x,ok,g in rows:
            if g!=split or not ok:
                continue
            t = clock(x,beta)
            if not .25<t<x['light']['end']-.25:
                continue
            error = abs(t-s['T'])
            errors.append(error)
            if (s['kind']=='positivo' and s['T']>10. and
                    x['m']['tick']<=s['start']+s['T']+4.5+1.e-7):
                primary.append(error)
    def metrics(values):
        a = np.array(values)
        return dict(n=len(a),mae=float(np.mean(a)) if len(a) else None,
                    hits=int(sum(a<.50)),over1=int(sum(a>=1.)))
    return dict(correction=correction,false=sum(not ok for _,_,ok,_ in rows),
                total=metrics(errors),primary=metrics(primary))


def choose(data):
    results = []
    for rule in ('confirmar','precisa','reciente','estricta','continua'):
        rows = list(extract(data,rule))
        for corrected in (False,True):
            results.append(dict(report(rows,corrected),rule=rule))
    # Cualquier falso cierre en desarrollo descarta la rama. La ventana corta es prioritaria.
    def value(r):
        a,b = r['total'],r['primary']
        return (2.*b['hits']+a['hits']-.32*a['over1']-.5*b['over1']-2.*a['mae'])
    viable = [r for r in results if r['false']==0 and r['total']['n']]
    if not viable:
        raise ValueError('Ninguna regla sin cierres falsos')
    winner = max(viable,key=value)
    rule = winner['rule']
    beta = learn(list(extract(data,rule))) if winner['correction'] else None
    return dict(rule=rule,beta=beta),results


def calibrate(cfg):
    photos,errors = [],[]
    n = stops = false = 0
    for name in CAL:
        data = list(bank(name))
        photos.extend(optical_rows(name,data))
        for s,seq,*_ in data:
            n += 1
            e = next((v['event'] for v in timeline(seq,DUMMY | cfg) if v['event']),None)
            if not e:
                continue
            stops += 1
            if not s['T'] or e['at']<s['start']+s['T']-1.e-7:
                false += 1
                continue
            errors.append((s['seed'],abs(e['t90']-s['T'])/e['spread']))
    assert n==368
    return dict(cfg,temporal=quantile_by_hand(errors),optical=calibrate_color(photos),
                calibration=dict(n=n,stops=stops,false=false),hashes=hashes(),prior=prior_config()['hashes'])


if __name__=='__main__':
    mode = sys.argv[1]
    if mode in ('piloto','elegir'):
        data = (json.loads((ROOT/'tune.json').read_text()) if mode=='piloto' else list(training()))
        assert len(data)==704
        choice,dev = choose(data)
        print(choice['rule'],bool(choice['beta']),flush=True)
        for r in dev:
            print(r,flush=True)
        if mode=='elegir':
            save(ROOT/'desarrollo.json',dict(choice=choice,dev=dev))
    elif mode=='calibrar':
        cfg = calibrate(json.loads((ROOT/'desarrollo.json').read_text())['choice'])
        save(ROOT/'politica.json',cfg)
        print(cfg)
    else:
        raise ValueError(mode)
