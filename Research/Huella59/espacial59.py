"""Contraste directo del campo reconstruido. El T90 no selecciona tomas para este estudio."""
import json,csv
import numpy as np
from banco59 import ROOT,OUT,HERE,pool_init,save
from lateral59 import HANDS,FOLDER
from banco45 import load_track
from muestras58 import extract
from verdad59 import field_at,geometry
from medir59 import measure

def data():
    for seed in HANDS:
        for r in json.loads((FOLDER/f'{seed}.json').read_text()):
            yield r

def samples():
    records,inputs = [],[]
    for r in data():
        z = load_track(FOLDER/(r['key']+'.npz'))
        f = extract(z,None)
        if not f:
            continue
        a,b,rest,u = f
        t = b[:,0]+u[0]-r['start']
        geo = geometry(r,r['shift'])
        y,d,g,pts,spot = field_at(geo,r,z['m'],t)
        delta = np.c_[z['at']-r['start'],z['delta']]
        delta = delta[np.isfinite(delta).all(1)]
        records.append(dict(key=r['key'],seed=r['seed'],slot=r['slot'],light=r['spec'],T=r['T'],start=r['start'],
           fps=r['fps'],t=t.tolist(),pts=pts.tolist(),y=y.tolist(),d=d.tolist(),truth=g.tolist(),
           spot=spot.tolist(),motion=delta.tolist()))
        inputs.append(f)
    return records,list(map(np.stack,zip(*inputs)))

def result(records,inputs):
    for i in range(0,len(records),64):
        part = records[i:i+64]
        w = measure(*(a[i:i+64] for a in inputs),show=True)
        for r,z in zip(part,w,strict=True):
            r.update(origin=z['origin'],maps=z['maps'],raw=z['raw'],rem=np.array(z['trail'])[:,1].tolist(),
                  null=z['post'][3],vis=z['post'][2],global_rem=np.array(z['trail'])[:,2].tolist())
    save(ROOT/'mapas.json',records)

def normalize(x):
    w = np.array(x,float)
    return w/w.sum() if w.sum()>1.e-6 else np.ones(25)/25.

def metrics(r):
    y,d,pts = [np.array(r[k]) for k in ('y','d','pts')]
    out = {k:r[k] for k in ('seed','slot','key','light','T','null','vis')}
    out.update(mass=np.mean(r['origin']),peak=max(r['origin']))
    if not r['T']:
        return out
    est = np.array(r['maps'])
    assert y.sum()>0
    target = normalize(y)
    for k,a in [('plana',np.ones(25)),('inicial',r['raw']),('red',r['origin']),('referencia',y)]:
        pred = normalize(a)
        centroid = pred@pts
        out[k+'_x'],out[k+'_y'] = centroid
        out[k+'_dist'] = np.linalg.norm(centroid-target@pts)
        out[k+'_tv'] = .5*abs(pred-target).sum()
    actual = d@y/np.dot(y,y)
    out.update(error_persistencia=abs(actual-r['rem']).mean(),
        error_final=abs(actual[-6:]-r['rem'][-6:]).mean(),error_mapa=abs(est-d).mean(),
        error_origen=abs(y-r['origin']).mean(),error_global=abs(np.array(r['global_rem'])-r['truth']).mean())
    return out

def summarize(rows):
    yes = [v for v in rows if v['T']]
    no = [v for v in rows if not v['T']]
    def mean(l,k):
        return float(np.mean([v[k] for v in l]))
    stats = {k:mean(yes,k) for k in yes[0] if k.startswith('error_') or k.endswith(('_tv','_dist'))}
    by = {(r['seed'],r['slot']):r for r in yes}
    idx = [(s,x) for s in HANDS for x in (0,3) if (s,x) in by and (s,x+2) in by]
    ordered = {}
    for key in ('plana','inicial','red','referencia'):
        def sep(s,x):
            a,b = by[s,x],by[s,x+2]
            def delta(k):
                return np.array([b[k+q]-a[k+q] for q in ('_x','_y')])
            axis = delta('referencia')
            return float(delta(key)@axis/np.linalg.norm(axis))
        q = np.array([sep(s,x) for s,x in idx])
        ordered[key] = dict(sentido=int((q>0.).sum()),separacion=float(q.mean()))
    return dict(positivos=len(yes),controles=len(no),pares=len(idx),lateral=ordered,errores=stats,
        respuesta={k:dict(huella=mean(g,'mass'),apoyo_nulo=mean(g,'null'),apoyo_cruce=mean(g,'vis'))
                for k,g in [('con',yes),('sin',no)]})

def main():
    pool_init()
    records,inputs = samples()
    result(records,inputs)
    rows = [metrics(r) for r in records]
    out = {k:summarize(group) for k,group in [('todos',rows),('luz',[v for v in rows if v['light']]),
         ('estable',[v for v in rows if not v['light']])]}
    save(HERE/'datos/Espacial.json',out)
    print(len(records),out['todos'],flush=True)
    with (OUT/'Espacial.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(next(v for v in rows if v['T'])))
        w.writeheader()
        w.writerows(rows)

if __name__=='__main__':
    main()
