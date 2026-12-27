"""Calibración por mano. La predicción temporal no recibe el apoyo del reposo."""
import numpy as np
from reloj49 import forest
from reconstruir57 import weights,save
from banco57 import ROOT,pool_init
from candidato55 import EPS

def vector(m,e,v,x):
    a,b = x['clean'],x['raw']
    d,f = v['memoria'],v['testigo']
    i = next((j for j,p in enumerate(m['calls']) if abs(p['at']-x['at'])<EPS),None)
    s = m['selection'][i] if i is not None else None
    t = e['t90'] if e else (s['time'] if s else .5*(d['time']+f['time']))
    c = a['time']
    z = .5*(c+t)
    active = max(d['resume'],f['resume'],a['resume'],b['resume'])
    basic = ['time','visible','resume','glare','mad','hit','amplitude','remaining']
    q = [p[key] for p in (a,b,d,f) for key in basic]
    for p in (a,b):
        q.extend([p[k] for k in ('q10','q90','sd','final','null','recent')])
    q.extend([*x['signal'],active,t,x['at']-m['m']['onset']-t,c-t,abs(c-t),z])
    for p in (d,f,b):
        q += [p['time']-t,p['time']-c,abs(p['time']-c)]
    if s:
        p,u = m['calls'][i],m['trust'][i]
        q += [1.,s['time']-t,s['time']-c,p['net']-t,p['age']-t,p['continuous']-t,s['visible'],
              p['amplitude'],p['contrast'],p['width'],u['noise'],u['gap'],u['resume'],u['phase'][0]-t,
              p['seq'][1],u['phase'][4],u['variation'],u['spread']]
    else:
        q += [0.]*18
    # La decisión de autorizar sí puede depender del reposo. Omitir la fecha
    # heredada si fue anterior al control de reposo de 9,8 s.
    check = v.get('check')
    h = m['h'] if not e else {}
    veto = [h.get('indice',-1.),h.get('dispersion',-1.),h.get('amplitud',-1.),
            min(check['margins']) if check else -1.,min(check['confidence']) if check else -1.,
            abs(np.diff(check['halves'])[0]) if check else -1.]
    if s:
        veto.extend([s['support'] or 0.,p['p'],p['veto'],u['accept']])
    else:
        veto.extend([-1.]*4)
    return t,np.array(q,dtype='f'),np.array(veto,dtype='f')

def infer(x,g,p):
    t = forest(x,p,'r')
    v = forest(np.c_[x,g],p,'p')
    return np.c_[t.mean(1),t[:,:,0].std(1),v.mean(1),v.std(1)]

def apply(batch):
    if not batch:
        return
    t,a,b = zip(*(vector(*item) for item in batch))
    q = infer(np.stack(a),np.stack(b),weights('confianza57'))
    for (_,_,_,x),base,row in zip(batch,t,q,strict=True):
        x.update(base=base,cal=row.tolist())

def fit(k):
    from observacion57 import prepared
    from entrenar53 import fit as train
    pool_init()
    rows = prepared('55')
    if k=='todos':
        rows += prepared('56')
    a,b,y,keys = [],[],[],[]
    for r in rows:
        v,x = r.get('obs56'),r.get('obs57')
        if not v or not x:
            continue
        e = r['predictions']['56']['value']
        t,f,g = vector(r['reader'],e,v,x)
        a.append(f)
        b.append(g)
        keys.append(r['key'])
        ok = bool(r['T'] and r['start']+r['T']<=x['at']+EPS)
        y.append([r['seed'],r['T'] or 0.,t,x['clean']['time'],float(ok),float(bool(e)),r['spec']])
    x,g,y = np.stack(a),np.stack(b),np.array(y)
    assert np.isfinite(x).all() and np.isfinite(g).all() and y[:,0].max()<1580001
    good = y[:,4]>0
    d = y[:,1]-y[:,2]
    z = y[:,1]-.5*(y[:,2]+y[:,3])
    hit = lambda v: np.clip((.62-abs(v))/.24,0.,1.)
    target = np.c_[d.clip(-1.50,1.50),d.clip(-.60,.60),z.clip(-1.50,1.50),z.clip(-.60,.60),
           hit(d),hit(z),hit(y[:,1]-y[:,3]),abs(z).clip(0.,2.)]
    w = (1.+.4*y[:,6])*(1.+1.45*y[:,5])
    pos = np.unique(y[:,0])
    fold = (np.random.default_rng(5706).permutation(len(pos))%5)[np.searchsorted(pos,y[:,0])]
    outputs = np.zeros((len(y),11))
    for j in range(6):
        ok = fold!=j
        use = ok&good
        assert not set(y[ok,0]).intersection(y[~ok,0])
        count = 95 if j<5 else 212
        p = train(x[use],target[use],w[use],'r',count,6,.28)
        # Calibración del permiso separada del error en segundos.
        p.update(train(np.c_[x,g][ok],y[ok,4],np.ones(ok.sum()),'p',count,4,.42))
        if j<5:
            outputs[~ok] = infer(x[~ok],g[~ok],p)
        print(j,len(pos),len(y),int(good.sum()),flush=True)
    np.savez(ROOT/f'pliegues-{k}.npz',cal=outputs,y=y,keys=np.array(keys))
    save('confianza57',p)

if __name__=='__main__':
    import sys
    fit(sys.argv[1])
