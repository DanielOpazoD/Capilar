"""Calibración por mano de errores, visibilidad del cruce y concordancia final con el reposo."""
from functools import lru_cache
import os,sys,json
import numpy as np
from banco58 import ROOT,save,pool_init
from red58 import load as model,save_model
from ver58 import load
from reloj49 import forest
from entrenar53 import fit
from candidato55 import EPS

def vector(m,e,v,l,x):
    t = x['at']
    span = t-x['onset']
    a,b = x['campo'],x['media']
    assert abs(v['at']-t)<EPS and abs(l['at']-t)<EPS
    idx = next((i for i,y in enumerate(m['calls']) if abs(t-y['at'])<EPS),None)
    z = m['selection'][idx] if idx is not None else None
    p = m['calls'][idx] if z else None
    u = m['trust'][idx] if z else None
    older = [v['memoria'],v['testigo'],l['clean'],l['raw']]
    times = [q['time'] for q in (a,b,*older)]
    median = float(np.median(times))
    prior = e['t90'] if e else z['time'] if z else median
    alt = .40*a['time']+.20*b['time']+.20*median+.20*v['memoria']['time']
    mid = .5*(prior+alt)
    feat = [prior,alt,mid,median,span-prior,span-alt,span-median,alt-prior,abs(alt-prior),
            np.ptp(times),np.std(times),*x['quality'],x['sat']]
    labels = 'time visible resume glare mad hit q10 q90 remaining'.split()
    for q in (a,b,*older):
        feat += [q[k] for k in labels]+[q['time']-prior,q['time']-alt,abs(q['time']-prior)]
    for q in (a,b):
        feat += [q[k] for k in ('sd','null','phase','rate','initial')]
    feat += [*x['shape'],*l['signal'][:14]]
    if z:
        feat += [1.,z['time']-prior,z['visible'],p['net']-prior,p['age']-prior,p['continuous']-prior,
             p['amplitude'],p['width'],p['contrast'],u['noise'],u['phase'][0]-prior,u['gap'],
             u['resume'],p['seq'][1],u['variation'],u['spread']]
    else:
        feat += [0.]*16
    # La rama que estima segundos nunca ve la distancia al reposo, los permisos
    # anteriores o las probabilidades de aprobar una emisión.
    code = [a['visible'],b['visible'],a['initial'],a['remaining'],a['phase'],a['null'],a['glare'],a['rate'],
            v['memoria']['visible'],l['clean']['visible'],*x['pre']]
    check = v.get('check')
    h = m['h'] if not e else {}
    gate = [h.get('indice',-1.),h.get('dispersion',-1.),h.get('amplitud',-1.),
         min(check['margins']) if check else -1.,min(check['confidence']) if check else -1.,
         l.get('cal',[-1.]*11)[9]]
    gate.extend([p['p'],p['veto'],u['accept'],z['support'] or 0.] if z else [-1.]*4)
    return [prior,alt,median],np.array(feat,'f'),np.array(code,'f'),np.array(gate,'f')

def infer(f,c,g,models):
    t = forest(f,models,'t')
    v = forest(c,models,'v')
    p = forest(np.c_[f,c,g],models,'p')
    return np.c_[t.mean(1),t[:,:,0].std(1),v.mean(1),v.std(1),p.mean(1),p.std(1)]

def apply(items):
    if items:
        q,f,c,g = map(np.stack,zip(*(vector(*v) for v in items)))
        for item,row,cal in zip(items,q,infer(f,c,g,model('ajuste58')),strict=True):
            item[-1].update(base=row.tolist(),cal=cal.tolist())

def inputs(r):
    return r['reader'],r['predictions']['57']['value'],r.get('obs56'),r.get('obs57'),r.get('x')

def can(r):
    m,e,v,l,x = inputs(r)
    return bool(x and v and l and m['m'] and abs(v['at']-x['at'])<EPS and abs(l['at']-x['at'])<EPS and
                abs(x['onset']-m['m']['onset'])<EPS and (not e or abs(e['at']-x['at'])<EPS))

def train():
    pool_init()
    seq = sum([load(k) for k in ('55','56','57')],[])
    rows = [r for r in seq if can(r)]
    base,f,c,g = map(np.stack,zip(*(vector(*inputs(r)) for r in rows)))
    y = np.array([[r['seed'],r['T'] or 0.,float(bool(r['T'] and r['T']+r['start']<=r['x']['at']+EPS)),
            float(bool(r['predictions']['57']['value'])),float(r['spec'])] for r in rows])
    assert np.isfinite(np.c_[f,c,g]).all() and y[:,0].max()<1590001
    ids = np.unique(y[:,0])
    fold = (np.random.default_rng(58721).permutation(len(ids))%5)[np.searchsorted(ids,y[:,0])]
    hit = lambda d: ((.62-abs(d))/.24).clip(0.,1.)
    d = y[:,1]-base[:,0]
    s = y[:,1]-base[:,1]
    v = .5*(d+s)
    target = np.c_[d.clip(-1.4,1.4),d.clip(-.6,.6),s.clip(-1.4,1.4),v.clip(-.6,.6),
              hit(d),hit(s),hit(v),abs(v).clip(0.,2.),hit(y[:,1]-base[:,2])]
    weights = (1.+y[:,3])*(1.+.30*y[:,4])
    print(len(seq),len(rows),len(ids),f.shape,c.shape,g.shape,flush=True)
    output = np.zeros((len(rows),14))
    for j in range(6):
        train = fold!=j
        yes = train&(y[:,2]==1)
        assert not set(y[train,0])&set(y[~train,0])
        n = 92 if j<5 else 205
        p = fit(f[yes],target[yes],weights[yes],'t',n,6,.19)
        p.update(fit(c[train],y[train,2],np.ones(train.sum()),'v',n,5,.41))
        p.update(fit(np.c_[f,c,g][train],y[train,2],np.ones(train.sum()),'p',n,5,.31))
        if j<5:
            output[~train] = infer(f[~train],c[~train],g[~train],p)
        print(j,yes.sum(),flush=True)
    np.savez(ROOT/'pliegues.npz',cal=output,y=y,base=base,keys=[r['key'] for r in rows])
    save_model('ajuste58',p)

def development():
    with np.load(ROOT/'pliegues.npz') as q:
        results = {k:(b.tolist(),y.tolist()) for k,b,y in zip(q['keys'],q['base'],q['cal'],strict=True)}
    for k in ('55','56','57'):
        for r in load(k):
            if r['key'] in results:
                r['x'].update(zip(('base','cal'),results[r['key']]))
            else:
                r['x'] = None
            yield r

if __name__=='__main__':
    train()
