"""Auditoría posterior a la inferencia. Deshacer el movimiento REAL del simulador."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import json,os,sys
from banco51 import ROOT,BANK,transport,geometry,save
from seguir51 import projection,CORE
import cv2 as cv

def undo(r,stamps,xy):
    t = stamps-r['start']
    inv = np.stack([cv.invertAffineTransform(transport(r,sec)) for sec in t])
    w = r['width']
    src = (xy+.5)*w/90.-.5
    ideal = src@inv[:,:,:2].transpose(0,2,1)+inv[:,None,:,2]
    return (ideal+.5)*90./w-.5

def audit(r,d,obj):
    hand,field,spot,axis = obj
    assert hand.target==r['target'] and np.allclose(spot,r['spot_xy'])
    usable = d['stamps']>=r['start']+r['release']-1.e-7
    mat = d['mat'][usable]
    stamps = d['stamps'][usable]
    assert len(stamps)>0
    radius = float(d['r'])
    uv = CORE@d['turn']*radius
    center = len(uv)//2
    assert np.allclose(uv[center],0.)
    direct = d['base']+d['delta'][usable]+d['shift']
    p = np.vstack([uv,uv+d['shift']])
    projected = np.concatenate([projection(mat,p),direct[:,None]],axis=1)
    actual = undo(r,stamps,projected)
    def stats(points):
        w = r['width']
        x,y = np.floor((points+.5)*w/90.).astype(int).transpose(2,0,1)
        h = field.shape[0]
        inside = (x>=0)&(x<w)&(y>=0)&(y<h)
        x,y = x.clip(0,w-1),y.clip(0,h-1)
        owner = np.where(inside,hand.owner[y,x],-1)
        intensity = np.where(inside,field[y,x],0.)
        centers = points[:,center]
        estimate = np.median(centers,axis=0)
        err = np.linalg.norm(centers-spot,axis=1)/radius
        dev = np.linalg.norm(centers-estimate,axis=1)/radius
        drift = np.linalg.norm(points-np.median(points,axis=0),axis=2)/radius
        nearest = np.argmin(abs(stamps-r['start']-(r['T'] or 10.)))
        return dict(estimate=estimate.tolist(),relative=float(np.median(err)),end=float(err[nearest]),
            drift=float(np.percentile(dev,95)),grid_drift=float(np.percentile(drift,95)),
            grid_half=float(np.mean(intensity>=.5)),target=float(np.mean(owner==hand.target)),
            neighbor=float(np.mean((owner>=0)&(owner!=hand.target))),
            center_ok=bool(np.all(owner[:,center]==hand.target)),
            p95=float(np.percentile(err,95)),center_half=float(np.mean(intensity[:,center]>=.5)))
    linear = actual[:,-1]
    simple = np.linalg.norm(linear-np.median(linear,axis=0),axis=1)/radius
    return dict(anatomia=stats(actual[:,:49]),optico=stats(actual[:,49:98]),
               traslacion=float(np.percentile(simple,95)),ajustes=float((mat[:,4]>0.).mean()),
               muestras=len(stamps),ocultas=int((~usable).sum()),radio=radius)

def hand(job):
    name,seed = job
    items = json.loads((BANK[name][0]/f'{seed}.json').read_text())
    shapes = {}
    observations = {}
    for r in items:
        if r['variant']=='nulo':
            continue
        with np.load(ROOT/'medidas'/(r['key']+'.npz'),allow_pickle=False) as src:
            if 'mat' not in src:
                continue
            d = dict(src)
        if r['shift'] not in shapes:
            shapes[r['shift']] = geometry(r,r['shift'])
        observations[r['key']] = audit(r,d,shapes[r['shift']])
    return observations

def compute(name):
    out = {}
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        for obs in pool.map(hand,[(name,i) for i in BANK[name][1]]):
            out.update(obs)
    save(ROOT/('sitios-'+name+'.json'),out)
    return out

def identity(rows):
    pos = [r for r in rows if r['variant']!='nulo']
    active = [r['site'] for r in pos if r.get('site')]
    result = dict(n=len(pos),maps=len(active))
    if not active:
        return result
    for site in ('anatomia','optico'):
        v = [s[site] for s in active]
        result[site] = dict(near25=sum(s['relative']<.25 for s in v),always=sum(s['center_ok'] for s in v),
            med={k:float(np.median([s[k] for s in v])) for k in ('relative','drift','grid_drift','end','p95')},
            avg={k:float(np.mean([s[k] for s in v])) for k in ('target','neighbor','grid_half','center_half')})
    result.update(traslacion=float(np.median([q['traslacion'] for q in active])),
                  ajuste=float(np.mean([q['ajustes'] for q in active])),
                  ocultas=sum(q['ocultas'] for q in active),visibles=sum(q['muestras'] for q in active))
    return result

def lateral(rows):
    # Tríos con la misma mano y luz. Pares con la misma mano y huella.
    trios,pares = defaultdict(dict),defaultdict(dict)
    for r in rows:
        if r.get('site') and r['variant']=='normal':
            trios[r['seed'],r['spec']][np.sign(r['shift'])] = r
            pares[r['seed'],r['shift']][r['spec']] = r
    result = {}
    for key in ('optico','anatomia'):
        def position(r):
            return np.array(r['site'][key]['estimate'])
        ratios = {True:[],False:[]}
        for (_,lit),group in trios.items():
            if len(group)!=3:
                continue
            a,b = group[-1],group[1]
            diff = np.subtract(b['spot_xy'],a['spot_xy'])
            ratios[lit].append((position(b)-position(a))@diff/(diff@diff))
        paired = []
        for g in pares.values():
            if len(g)==2:
                paired.append(np.linalg.norm(position(g[1])-position(g[0]))/g[0]['site']['radio'])
        def s(vals):
            return dict(n=len(vals),median=float(np.median(vals)),p95=float(np.percentile(vals,95)))
        result[key] = dict(sin=s(ratios[False]),con=s(ratios[True]),luz=s(paired))
    return result

if __name__=='__main__':
    name = sys.argv[1]
    if name=='examen':
        from examen51 import sealed
        sealed()
    data = compute(name)
    from preparar51 import cases
    rows = [dict(r,site=data.get(r['key'])) for _,r in cases(name)]
    print(identity(rows),lateral(rows))
