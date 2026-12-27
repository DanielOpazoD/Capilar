"""Medir la reconstrucción contra otra toma. La verdad óptica no entra en el lector."""
from collections import defaultdict
from hashlib import sha256
from concurrent.futures import ProcessPoolExecutor
import json,sys,os
import numpy as np
from banco57 import ROOT,HERE,OUT,prior,old,BANK,pool_init,files,save
from pares57 import family,clean
from muestras56 import shot,previous
from banco45 import load_track
from reconstruir57 import reconstruct
from espectro57 import contrast,smooth,target
from campo55 import lag
from reflejo56 import light

def shoulder(rgb):
    # Control físico motivado por Neon. Valores de cámara fijos, desconocidos en cada toma.
    linear = (rgb.astype('f')/65535.).clip(.025,.98)**2.2
    k = .29
    z = linear/(1.+k*(1.-linear))
    ref = np.partition(z[:,:,50:86],8,axis=2)[:,:,8]
    x = smooth(z[:,:,:25]*(np.median(ref,1,keepdims=True)/ref)[:,:,None])
    dx = np.maximum(0.,x-np.partition(x,4,axis=1)[:,4:5])
    w = (np.min(dx,3)*(np.max(x,3)<.79))[:,:,:,None]
    diff = (dx*w).sum((1,2))
    tint = ((diff+.38)/(diff.mean(1,keepdims=True)+.38)).clip(.76,1.24)[:,None,None]
    amount = np.minimum(.8*np.min(x/tint,axis=3),.65*dx[:,:,:,0]/tint[:,:,:,0])
    diffuse = x-amount[:,:,:,None]*tint
    return contrast(np.log((diffuse*(1.+k)/(1.+k*diffuse)).clip(.0001))/2.2)

def pair(job):
    index,path,cleanpath = job
    z = load_track(path)
    item = shot(z,None)
    if item:
        at,a,b = item
        other = clean((0,cleanpath,z['m']['onset'],at))
        if other:
            return index,a,b,other[1]

def acquire(rows,folder,pool):
    lookup = defaultdict(list)
    for r in rows:
        if family(r) and not r['spec']:
            lookup[family(r)].append(r)
    links,jobs = [],[]
    for r in rows:
        match = lookup.get(family(r),[])
        if r['spec'] and len(match)==1:
            q = match[0]
            assert not q['spec'] and q['seed']==r['seed'] and q['start']==r['start']
            root = folder or old.ROOT/r['bank']
            jobs.append((len(links),files(root,r)[1],files(root,q)[1]))
            links.append((r,q))
    response = []
    for j in range(0,len(jobs),72):
        work = [v for v in pool.map(pair,jobs[j:j+72],chunksize=5) if v]
        if not work:
            continue
        ids,a,b,truth = zip(*work)
        a,b,truth = map(np.stack,(a,b,truth))
        v = reconstruct(a,b)
        ref = target(truth)
        v['shoulder'] = shoulder(a)
        proj = light(a)[0][:,:,:25]*100.
        vectors = {k:lag(arr,b[:,:,0]).sum(1) for k,arr in [('raw',v['raw']),('projection',proj),('clean',v['clean'])]}
        sham = reconstruct(truth,b)
        for t,i in enumerate(ids):
            r,q = links[i]
            y = ref[t]
            uncertainty = .85+v['sd'][t].mean(1)
            misfit = abs((v['clean'][t]-y).mean(1))
            info = dict(hand=r['seed'],key=r['key'],reference=q['key'],slot=r['slot'],kind=r['variant'],
                identity=float(abs(sham['clean'][t]-y).mean()),sd=float(uncertainty.mean()),
                worst=float((misfit/uncertainty).max()),
                direction={k:u[t].tolist() for k,u in vectors.items()})
            for key in ('raw','analytic','shoulder','clean'):
                error = v[key][t]-y
                info[key] = [float(abs(error).mean()),float(np.mean(error**2)),float(abs(error.mean(1)).mean())]
            response.append(info)
    return dict(total=len(jobs),pairs=response)

def interval(items,key):
    agg = defaultdict(lambda:np.zeros(2))
    for v in items:
        agg[v['hand']] += [v[key][0]-v['raw'][0],1.]
    data = np.stack(list(agg.values()))
    n = len(data)
    draws = np.random.default_rng(57430).multinomial(n,[1./n]*n,size=5000)@data
    return np.percentile(draws[:,0]/draws[:,1],[2.5,97.5]).tolist()

def band(pack):
    # Un solo máximo por mano histórica sobre todos los instantes y comparaciones.
    worst = defaultdict(float)
    for v in pack['pairs']:
        worst[v['hand']] = max(worst[v['hand']],v['worst'])
    scores = np.sort(list(worst.values()))
    return dict(n=len(scores),multiplier=float(scores[int(np.ceil(.90*(len(scores)+1)))-1]))

def summary(pack,coef):
    items = pack['pairs']
    n = len(items)
    if not n:
        return dict(available=0,total=pack['total'])
    score = dict(total=pack['total'],available=n,hands=len(set(v['hand'] for v in items)),
           identity=np.mean([v['identity'] for v in items]),better=sum(v['clean'][0]<v['raw'][0] for v in items))
    for key in ('raw','analytic','shoulder','clean'):
        a,b,c = np.mean([v[key] for v in items],axis=0)
        score[key] = dict(mae=a,rmse=float(np.sqrt(b)),curve=c,delta_ci=interval(items,key))
    track = defaultdict(dict)
    covered = defaultdict(list)
    for r in items:
        track[r['hand']][r['slot']] = r
        covered[r['hand']].append(r['worst']<=coef)
    opposite = [(r[1],r[2]) for r in track.values() if 1 in r and 2 in r and r[1]['kind']=='onda']
    score['inversions'] = dict(n=len(opposite),**{k:int(sum(np.dot(x['direction'][k],y['direction'][k])<0.
                    for x,y in opposite)) for k in ('raw','projection','clean')})
    score['inside'] = sum(all(q) for q in covered.values())
    return score

def main(k):
    from previa57 import obtain
    pool_init()
    with ProcessPoolExecutor(2,initializer=pool_init) as pool:
        if k=='antes':
            data = acquire(previous(),None,pool)
            save(ROOT/'parejas-55.json',data)
            v = band(data)
            save(HERE/'banda57.json',v)
            print('escala',v,flush=True)
            for name in ('examen','luz'):
                rows = json.loads((prior.ROOT/f'resultados-{name}.json').read_text())['rows']
                pack = acquire(rows,prior.BANK[name][0],pool)
                print(name,summary(pack,v['multiplier']),flush=True)
            return
        from examen57 import sealed
        from banco57 import EXAMS
        tag = sealed()
        out = {}
        total,items = 0,[]
        coef = json.loads((HERE/'banda57.json').read_text())['multiplier']
        for name in ('examen','luz','doble'):
            pack = acquire(obtain(name),BANK[name][0],pool)
            save(ROOT/f'parejas-{name}.json',pack)
            out[name] = summary(pack,coef)
            total += pack['total']
            items.extend(pack['pairs'])
            print(name,len(pack['pairs']),flush=True)
        out['total'] = summary(dict(total=total,pairs=items),coef)
        assert tag==sealed()
        (HERE/'datos').mkdir(exist_ok=True)
        save(HERE/'datos/Reconstruccion.json',out)
        print(out['total'])

if __name__=='__main__':
    main(sys.argv[1])
