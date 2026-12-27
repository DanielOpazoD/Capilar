"""La geometría verdadera se consulta exclusivamente al puntuar las predicciones guardadas."""
import csv,json
import numpy as np
from onda54 import DIR,HANDS,HERE
from banco54 import OUT

def read():
    pairs = []
    for seed in HANDS:
        rows = json.loads((DIR/f'{seed}.json').read_text())
        assert len(rows)==4 and len(set(x['T'] for x in rows))==1
        for a,b in (rows[:2],rows[2:]):
            assert not a['wave'] and b['wave'] and a['spec']==b['spec']
            out = dict(hand=seed,spec=a['spec'],delay=a['delay54'],T=a['T'],uniform=a['key'],wave=b['key'],
                     usable=bool(a['probe'] and b['probe']),axis=a['direction'])
            if out['usable']:
                v = np.array([np.cos(a['direction']),np.sin(a['direction'])])
                for k in ('color','rojo'):
                    for r,label in [(a,'uniform'),(b,'wave')]:
                        estimate = np.array(r['probe'][k])
                        out[k+label] = float(estimate@v)
                        out[k+label+'_norm'] = float(np.linalg.norm(estimate))
            pairs.append(out)
    return pairs

def group(a):
    items = [r for r in a if r['usable']]
    res = dict(n=len(a),pairs=len(items),hands=len(set(r['hand'] for r in items)))
    if not items:
        return res
    _,ix = np.unique([r['hand'] for r in items],return_inverse=True)
    n = res['hands']
    rng = np.random.default_rng(545402)
    wt = rng.multinomial(n,np.full(n,1./n),size=5000)[:,ix]
    wt = wt/wt.sum(1,keepdims=True)
    for k in ('color','rojo'):
        x,y,p,q = np.array([[r[k+s] for s in ('uniform','wave','uniform_norm','wave_norm')] for r in items]).T
        def score(v):
            return dict(wins=int(v.sum()),interval=np.percentile(wt@v,[2.5,97.5]).tolist())
        res[k] = dict(direction=score(y>0.),control=score(x>0.),difference=score(y>x),
                       magnitude=score(q>p),ties=int((p==q).sum()),median=float(np.median(y-x)),
                       mean=float((y-x).mean()),mean_ci=np.percentile(wt@(y-x),[2.5,97.5]).tolist())
    return res

def main():
    a = read()
    info = dict(total=group(a))
    for key in ('spec','delay'):
        info[key] = {str(x):group([r for r in a if r[key]==x]) for x in sorted(set(r[key] for r in a))}
    (HERE/'datos'/'Ondas.json').write_text(json.dumps(info,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    with (OUT/'Ondas.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(max(a,key=len)))
        w.writeheader()
        w.writerows(a)
    print(info['total'])

if __name__=='__main__':
    main()
