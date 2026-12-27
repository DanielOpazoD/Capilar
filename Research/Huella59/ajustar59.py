"""Dos modelos separados. Los segundos se estiman sin el canal de reposo."""
import json
import numpy as np
from banco59 import ROOT,pool_init
from ajustar58 import vector as old
from candidato58 import prev,EPS
from red59 import load,save_model
from entrenar53 import fit
from reloj49 import forest

def aligned(m,e,v,l,x,w):
    return bool(v and l and x and w and x.get('local') and x.get('cal') and m['m'] and
        all(abs(p['at']-w['at'])<EPS for p in (x,v,l,e or x)) and
        all(abs(p['onset']-w['onset'])<EPS for p in (x,m['m'],e or x)))

def eligible(m,d,w):
    return (not d['wait'] and 'veto_at' not in d and 'veto' not in d['why']
          and prev.eligible(m) and len(m['calls'])<=1
          and (not m['calls'] or abs(m['calls'][0]['at']-w['at'])<EPS)
          and 9.8-EPS<=w['at']-w['onset']<=10.+EPS)

def vector(m,e,v,l,x,w):
    prior,feat,_,check = old(m,e,v,l,x)
    t = prior[0] if e else x['base'][0]+.5*(x['cal'][1]+x['local'][0])
    tr = np.asarray(w['trail'])
    b = tr[:,0]
    pts = np.array([t-.9,t-.45,t,t+.45,t+.9,.5*t,1.5*t])
    z = np.clip((pts-b[0])/(b[-1]-b[0])*45.,0.,45.)
    i = np.minimum(44,z.astype(int))
    local = tr[i,1:]+(z-i)[:,None]*(tr[i+1,1:]-tr[i,1:])
    delta = local[:2]-local[[4,3]]
    post = w['post']
    voters = [x['campo'],x['media'],l['raw'],l['clean'],v['memoria'],v['testigo']]
    lo = min(p['visible'] for p in voters)
    gap = np.ptp([p['time'] for p in voters])
    tilt = abs(x['base'][0]-x['base'][1])
    f = np.r_[t,post[0]-t,post,local.ravel(),delta.ravel(),feat,x['cal'][:10],x['local']]
    gate = np.r_[post,w['pre'],x['pre'],check,x['cal'][10:],x['sat'],lo,gap,tilt,t]
    return t,f,gate,[lo,gap,tilt,x['sat'],x['cal'][10],x['cal'][12],min(x['cal'][4],x['local'][2])]

def infer(f,g,p):
    a = forest(f,p,'t')
    b = forest(g,p,'v')
    return np.c_[a.mean(1),a[:,:,0].std(1),b.mean(1),b.std(1)]

def apply(m,e,v,l,x,w):
    if aligned(m,e,v,l,x,w):
        t,f,g,limits = vector(m,e,v,l,x,w)
        o = infer(f[None],g[None],load('ajuste59'))[0]
        w.update(t=t,limits=limits,cal=o.tolist())

def rows():
    from historico59 import read
    for k in ('55','56','57','58'):
        hist = read(k)
        w = json.loads((ROOT/f'campo-{k}.json').read_text())
        with np.load(ROOT/f'trazas-{k}.npz') as z:
            for r,s,b,key in zip(hist,w,z['tr'],z['keys'],strict=True):
                assert r['key']==key
                m,e,v,l,x = (r[a] for a in ('reader','event','obs56','obs57','x'))
                if not aligned(m,e,v,l,x,s):
                    continue
                s['trail'] = b
                t,f,g,limits = vector(m,e,v,l,x,s)
                ok = bool(r['T'] and s['at']>=r['start']+r['T']-EPS)
                yield [r['seed'],r['T'] or 0.,ok,bool(e),not e and eligible(m,r['diag'],s),
                      r['spec'],t],f,g,limits,s['post'],s['pre'],key

def train():
    pool_init()
    y,f,g,limits,post,pre,keys = map(np.stack,zip(*rows()))
    assert np.isfinite(np.c_[y,f,g,limits,post,pre]).all() and y[:,0].max()<1600001
    ids,goal,ok,seen,near,spec,t = y.T
    hands = np.unique(ids)
    fold = (np.random.default_rng(59931).permutation(len(hands))%5)[np.searchsorted(hands,ids)]
    d = goal-t
    h = goal-post[:,0]
    hit = lambda v: ((.64-abs(v))/.28).clip(0.,1.)
    target = np.c_[d.clip(-.6,.6),d.clip(-1.35,1.35),h.clip(-1.35,1.35),hit(d),hit(h),
           abs(d).clip(0.,2.),(d>.45).astype(float),(d<-.45).astype(float)]
    weights = (1.+1.5*seen)*(1.+.25*spec)
    print(y.shape,f.shape,g.shape,len(hands),seen.sum(),near.sum(),flush=True)
    output = np.zeros((len(y),11))
    for j in range(6):
        learn = fold!=j
        yes = learn&(ok>0.)
        assert not set(ids[learn])&set(ids[~learn])
        n = 98 if j<5 else 216
        p = fit(f[yes],target[yes],weights[yes],'t',n,7,.16)
        p.update(fit(g[learn],ok[learn],np.ones(learn.sum()),'v',n,5,.31))
        if j<5:
            output[~learn] = infer(f[~learn],g[~learn],p)
        print(j,yes.sum(),flush=True)
    np.savez(ROOT/'pliegues.npz',y=y,cal=output,limits=limits,post=post,pre=pre,keys=keys)
    save_model('ajuste59',p)

if __name__=='__main__':
    train()
