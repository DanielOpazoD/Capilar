"""Réplica posterior con una sola demora continua por mano. Política y modelos ya cerrados."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import os
import numpy as np
from scipy.optimize import brentq
import torch

from banco38 import ROOT, Long, curve, prior, seeds, BANKS, decode, observe
from comparador38 import before
from inferir37 import initial_frame
from inferir38 import clocks
from politica38 import policy, decision
from evaluar38 import safety, table, bootstrap
from fijar37 import save

START = 1050001
COUNT = 240
DEST = ROOT/'replica'


def cases(seed):
    rng = np.random.default_rng([38539,seed])
    u = rng.uniform
    # El margen se extrae del mismo intervalo en los cuatro tramos.
    delay = u(.50,4.99)
    t = 10.+2*((seed-START)%4)+u(.001,1.999)
    r = next(prior(seed,'examen'))
    r.update(seed=seed,kind='positivo',T=t,common=False,shape=u(.74,1.85),
             mixed=bool(rng.integers(2)),fast=u(1.42,2.05),slow=u(.65,1.03),
             fraction=u(.20,.75),neighbor=bool(rng.integers(2)),noise=388000000+seed,
             replica=False,slot=0)
    if (seed-START)//4%3==0:
        r.update(sweep=u(.12,.4),peak=u(.1,3.),tint=u(.81,1.19,3).tolist())
    r['spot'] *= 1.5
    end = brentq(lambda x:float(curve(x,r))-.01,t,120.)
    assert abs(curve(t,r)-.1)<1.e-7 and abs(curve(end,r)-.01)<1.e-7
    fps = r['fps']
    origin = round(r['start']*fps)
    stops = dict(antes=.85*t,t90=t+delay,t99=end+delay)
    counts = {k:origin+int(np.floor(v*fps))+1 for k,v in stops.items()}
    r.update(counts=counts,length=(min(40*fps,max(counts.values()))-origin)/fps)
    for kind in ('positivo','control'):
        key = sha256(f'rep38/{seed}/{kind}'.encode()).hexdigest()[:24]
        yield dict(r,key=key,kind=kind,T=t if kind=='positivo' else None),end,delay


def inspect(seed):
    torch.set_num_threads(1)
    path = DEST/f'{seed}.json'
    if path.exists():
        return json.loads(path.read_text())
    cfg = policy()
    pairs = list(cases(seed))
    scene = Long(pairs[0][0])
    results = []
    for spec,end,delay in pairs:
        r = scene.render(spec,DEST/'clips')
        file = DEST/'clips'/(r['key']+'.mp4')
        assert sha256(file.read_bytes()).hexdigest()==r['sha256']
        t,im,precise = decode(file)
        assert len(t)==min(max(r['counts'].values()),40*r['fps'])
        assert np.max(abs(t-np.arange(len(t))/r['fps']))<.001
        for label,n in r['counts'].items():
            truth = r['T'] or 0.
            elapsed = (n-1)/r['fps']-r['start']
            flag = ('límite' if n>len(t) else 'control' if not truth else
                    'antes' if elapsed<truth else 'observable')
            if flag=='observable':
                margin = elapsed-(truth if label=='t90' else end)
                assert .40<margin<5.
            row = dict(bank='replica',key=r['key'],group=seed,sha=r['sha256'],label=label,
                       duration=elapsed,T=truth,flag=flag,delay=delay)
            vals = dict.fromkeys(('37','38','confirmado'))
            if flag!='límite':
                meta,x = observe(t[:n],im[:n],precise[:n])
                if x is not None:
                    old,_ = before(x,meta,lambda:initial_frame(file))
                    if 'final' in old:
                        v = clocks(x[None])[0]
                        vals['37'] = old['final']
                        vals['38'] = decision(old,v,cfg)['final']
                        vals['confirmado'] = decision(old,v,cfg,require=True).get('final')
            results.append(dict(row,**vals))
        del im,precise
    temp = path.with_suffix('.part')
    save(temp,results)
    temp.replace(path)
    return results


def run():
    groups = range(START,START+COUNT)
    assert all(not set(groups).intersection(seeds(k)) for k in BANKS)
    (DEST/'clips').mkdir(parents=True,exist_ok=True)
    rows = []
    with ProcessPoolExecutor(int(os.environ.get('NCPU','6'))) as pool:
        for i,batch in enumerate(pool.map(inspect,groups),1):
            assert len(batch)==6 and all(r['group']==START+i-1 for r in batch)
            rows.extend(batch)
            if i%10==0:
                print(i,flush=True)
    assert len({r['sha'] for r in rows})==len({r['key'] for r in rows})==2*COUNT
    result = dict(hands=COUNT,cuts=len(rows),safety=safety(rows))
    for label in ('t90','t99'):
        sample = [r for r in rows if r['flag']=='observable' and r['label']==label]
        assert len(sample)==len({r['group'] for r in sample})
        result[label] = dict(pooled=table(sample),paired=bootstrap(sample),
                             absent=COUNT-len(sample),by_group={
                                 str(i):table([r for r in sample if i<r['T']<i+2])
                                 for i in range(10,18,2)})
    save(ROOT/'replica.json',result)


if __name__=='__main__':
    run()
