"""Diagnóstico posterior. Desacoplar la duración del registro del T90, sin elegir otro lector."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import numpy as np
from scipy.optimize import brentq
import torch
from banco38 import ROOT,Long,prior,curve,decode,observe
from observar38 import AXIS
from inferir37 import initial_frame
from inferir38 import clocks
from comparador38 import before
from politica38 import decision,policy
from evaluar38 import table
from fijar37 import save

DEST = ROOT/'horizontes'
GROUPS = range(1060001,1060301)
STOPS = (20,27,35)
ARMS = ('37','38','comprimido')


def simulate(seed):
    torch.set_num_threads(1)
    out = DEST/f'{seed}.json'
    if out.exists():
        return json.loads(out.read_text())
    rng = np.random.default_rng([3867,seed])
    u = rng.uniform
    r = next(prior(seed,'examen'))
    fps = r['fps']
    t90 = 8.+2*((seed-GROUPS.start)%5)+u(.001,1.999)
    r.update(T=t90,seed=seed,slot=0,kind='positivo',common=False,shape=u(.72,1.82),
             mixed=bool(rng.integers(2)),fast=u(1.45,2.02),slow=u(.65,1.04),fraction=u(.21,.72),
             start=4.,length=35.+1./fps,neighbor=bool(rng.integers(2)),noise=392000000+seed,
             replica=False,key=sha256(f'horizonte/{seed}'.encode()).hexdigest()[:24])
    t99 = brentq(lambda t:float(curve(t,r))-.01,t90,120.)
    assert abs(curve(t90,r)-.1)<1.e-7
    file = DEST/'clips'/(r['key']+'.mp4')
    info = Long(r).render(r,DEST/'clips')
    assert sha256(file.read_bytes()).hexdigest()==info['sha256']
    sec,im,precise = decode(file)
    assert len(sec)==39*fps+1 and np.max(abs(sec-np.arange(len(sec))/fps))<.001
    results = []
    for stop in STOPS:
        n = (stop+4)*fps+1
        meta,x = observe(sec[:n],im[:n],precise[:n])
        rec = dict(key=r['key'],group=seed,sha=info['sha256'],T=t90,rest=t99,stop=stop)
        vals = dict.fromkeys(ARMS)
        if x is not None:
            b,_ = before(x,meta,lambda:initial_frame(file))
            if 'final' in b:
                v = clocks(x[None])[0]
                vals['37'] = b['final']
                vals['38'] = decision(b,v,policy())['final']
                vals['comprimido'] = v['compact']
                # Otro contraste de sensibilidad. Tras el T99 conocido en el simulador,
                # alargar solo la última muestra registrada con la admisión original fija.
                if stop<35 and t99<stop and v['end']>=stop-.5:
                    last = np.flatnonzero(x[:,-1])[-1]
                    if AXIS[last]+meta['onset']-4.>=t99:
                        y = x.copy()
                        y[last+1:] = 0.
                        y[(AXIS>AXIS[last])&(AXIS<=35.)] = y[last]
                        extended = clocks(y[None])[0]
                        rec['still'] = {'37':b['final'],'38':decision(b,extended,policy())['final'],
                                        'comprimido':extended['compact']}
        results.append(dict(rec,**vals))
    temp = out.with_suffix('.part')
    save(temp,results)
    temp.replace(out)
    return results


def drift(pairs):
    def describe(d):
        return dict(n=len(d),median=float(np.median(d)),p90=float(np.quantile(d,.9)),
                    above_half=int((d>=.50).sum())) if len(d) else dict(n=0)
    return {k:describe(np.array([abs(a[k]-b[k]) for a,b in pairs])) for k in ARMS}


def main():
    (DEST/'clips').mkdir(parents=True,exist_ok=True)
    groups = []
    with ProcessPoolExecutor(int(os.environ.get('NCPU','6'))) as pool:
        for i,row in enumerate(pool.map(simulate,GROUPS),1):
            assert [x['stop'] for x in row]==list(STOPS)
            assert len({x['key'] for x in row})==1
            assert all((x['37'] is None)==(x['38'] is None) for x in row)
            groups.append(row)
            if i%20==0:
                print(i,flush=True)
    assert len({r[0]['sha'] for r in groups})==len(GROUPS)
    out = dict(files=len(groups),main={},short={},common={},motion={},still={},late={})
    long = [r for r in groups if r[0]['T']>10.]
    common = [r for r in long if all(x['38'] is not None for x in r)]
    for j,t in enumerate(STOPS):
        out['main'][str(t)] = table([r[j] for r in long],ARMS)
        out['short'][str(t)] = table([r[j] for r in groups if r[j]['T']<=10.],ARMS)
        out['common'][str(t)] = table([r[j] for r in common],ARMS)
        if t==35:
            continue
        pairs = [(r[j],r[2]) for r in long if r[j]['38'] is not None and r[2]['38'] is not None]
        out['motion'][str(t)] = drift(pairs)
        out['late'][str(t)] = drift([(a,b) for a,b in pairs if a['rest']<=t])
        out['still'][str(t)] = drift([(r[j],r[j]['still']) for r in long if 'still' in r[j]])
    save(ROOT/'horizontes.json',out)


if __name__=='__main__':
    main()
