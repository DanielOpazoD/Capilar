"""Comparar la malla observada con la huella generada. Sin dar esa huella al lector."""
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json,os,csv,sys
import numpy as np
import torch
from centro50 import EXAM,FOLDER,HANDS,SHIFTS,geometry,motion
from banco50 import ROOT,HERE,OUT
from banco45 import load_track
from malla50 import lattice,frame,build
from rasgos50 import compute
from motor49 import decide
from candidato50 import propose,models,summarize
from examenB45 import isolated

def assess(r,z,hand,field,spot,axis):
    b = frame(z)
    if not b:
        return
    m = z['m']
    t = z['at']-r['start']
    good = (t>=max(r['release'],.60))&(z['at']<=b['at']+1.e-7)&(z['support']>=.4)&(z['spread']<1.25)
    if not good.any():
        return
    delta = z['delta'][good]-motion(t[good],r)
    coords = lattice(m)[:1089]
    nominal = coords[544]+delta
    err = np.linalg.norm(nominal-spot,axis=1)
    correction = np.median(nominal-axis,axis=0)
    radius = m['radius']
    direction = spot-axis
    size = np.linalg.norm(direction)
    xyz = coords[None,:,:]+delta[:,None,:]
    x,y = np.floor((xyz+.5)*r['width']/90.).astype(int).transpose(2,0,1)
    h,w = field.shape
    inside = (x>=0)&(x<w)&(y>=0)&(y<h)
    x,y = x.clip(0,w-1),y.clip(0,h-1)
    weight = np.where(inside,field[y,x],0.)
    nearest = np.where(inside,hand.owner[y,x],-1)
    core = np.zeros((33,33),bool)
    core[8:25,8:25] = True
    half = weight>=.50
    middle = np.median(nominal,axis=0)
    return dict(radius=float(radius),distance=float(np.median(err)),relative=float(np.median(err)/radius),
        center_half=float(np.mean(half[:,544])),center_weight=float(weight[:,544].mean()),
        grid_half=float(half.mean()),inner_half=float(half[:,core.ravel()].mean()),
        target=float(np.mean(nearest==hand.target)),neighbor=float(np.mean((nearest>=0)&(nearest!=hand.target))),
        track95=float(np.percentile(np.linalg.norm(nominal-middle,axis=1),95)/radius),
        near25=bool(np.median(err)<.25*radius),true_delta=float(size),
        predicted=middle.tolist(),truth=spot.tolist(),anatomy=axis.tolist(),
        half_majority=bool(np.mean(half[:,544])>=.5))

def eval_video(r,z,base):
    events,h = decide(r['cuts']['10']['47'],z)
    e = events['49']
    if z and h['motivo']=='recuperación ambigua' and h.get('indice',0.)>=.98:
        obs = build(base/'clips'/(r['key']+'.mp4'),z)
        if obs:
            d = compute(z,obs)
            p = summarize({k:d[k][None] for k in ('x','g')},models())
            e = propose(e,h['motivo'],h['indice'],d['at'],d['onset'],d['has'],
                           p['t'][0],p['sd'][0],p['scores'][0],z['m'])
    return isolated(e,r)

def work(task):
    kind,seed,results = task
    torch.set_num_threads(1)
    base = EXAM[0] if kind=='principal' else FOLDER
    rows = json.loads((base/f'{seed}.json').read_text())
    cache = {}
    out = []
    for r in rows:
        if r['variant']=='nulo':
            continue
        x = r.get('shift',0.)
        if x not in cache:
            cache[x] = geometry(r,x)
        hand,field,spot,axis = cache[x]
        assert hand.target==r['target'] and np.allclose(hand.xy,r['center'])
        z = load_track(base/(r['key']+'.npz'))
        p = results[r['key']] if results else eval_video(r,z,base)
        out.append(dict(seed=seed,key=r['key'],shift=x,group=kind,variant=r['variant'],
           glove=r['glove'],T=r['T'],ok=p['ok'],fp=p['fp'],hit=p['hit'],error=p['error'],
           has=bool(p['value']),geo=assess(r,z,hand,field,spot,axis)))
    return out

def stats(rows):
    yes = [r['geo'] for r in rows if r['geo']]
    if not yes:
        return dict(n=len(rows),mapped=0)
    return dict(n=len(rows),mapped=len(yes),near25=sum(g['near25'] for g in yes),
        half_majority=sum(g['half_majority'] for g in yes),
        med={k:float(np.median([g[k] for g in yes])) for k in ('radius','relative','distance','true_delta','track95')},
        p90=float(np.percentile([g['relative'] for g in yes],90)),
        mean={k:float(np.mean([g[k] for g in yes])) for k in ('target','neighbor','center_half','center_weight','grid_half','inner_half')},
        yes=sum(bool(r['T']) for r in rows),ok=sum(r['ok'] for r in rows),fp=sum(r['fp'] for r in rows),
        hit=sum(r['hit'] for r in rows),mae=float(np.mean([r['error'] for r in rows if r['ok']])) if any(r['ok'] for r in rows) else None)

def matched(rows):
    hands = defaultdict(dict)
    for r in rows:
        if r['geo']:
            hands[r['seed'],r['variant']][r['shift']] = r
    contrast = []
    for h in hands.values():
        if len(h)!=3:
            continue
        l,m,r = [h[k]['geo'] for k in SHIFTS]
        vec = np.subtract(r['truth'],l['truth'])
        shift = np.subtract(r['predicted'],l['predicted'])
        slope = shift@vec/(vec@vec)
        contrast.append([slope,np.linalg.norm(vec),shift@vec/np.linalg.norm(vec),
                         m['relative'],(l['relative']+r['relative'])*.5])
    a = np.array(contrast)
    return dict(n=len(a),median=np.median(a,0).tolist(),p25=np.percentile(a,25,axis=0).tolist(),
             p75=np.percentile(a,75,axis=0).tolist(),below_half=int(sum(a[:,0]<.5)))

def main(kind):
    seeds = EXAM[1] if kind=='principal' else HANDS
    available = defaultdict(dict)
    if kind=='principal':
        for r in json.loads((ROOT/'resultados.json').read_text()):
            available[r['seed']][r['key']] = r['predictions']['50']
    with ProcessPoolExecutor(7) as pool:
        rows = sum(pool.map(work,[(kind,i,available[i]) for i in seeds]),[])
    (ROOT/('sitio-'+kind+'.json')).write_text(json.dumps(rows,allow_nan=False,ensure_ascii=False))
    out = dict(all=stats(rows),issued=stats([r for r in rows if r['has']]),
        by={str(s):stats([r for r in rows if r['shift']==s]) for s in sorted({r['shift'] for r in rows})})
    if kind!='principal':
        out['paired'] = {k:matched([r for r in rows if r['variant']==k]) for k in ('camara','parcial')}
        out['center'] = stats([r for r in rows if r['shift']==0])
        out['side'] = stats([r for r in rows if r['shift']!=0])
        out['side_issued'] = stats([r for r in rows if r['shift']!=0 and r['has']])
    for folder in (HERE/'datos',OUT):
        (folder/('Centro-'+kind+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=1,allow_nan=False)+'\n')
    print(kind,out.get('paired',{}))
    for k in ['all','issued','center','side','side_issued']:
        if k in out:print(k,out[k],flush=True)

if __name__=='__main__':
    for name in sys.argv[1:]:
        main(name)
