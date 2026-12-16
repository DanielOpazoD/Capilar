"""Verdad espacial exclusivamente para auditoría posterior al cierre del lector."""
from concurrent.futures import ProcessPoolExecutor
import json
import os
import numpy as np
import torch
from simular33 import motion
from banco44 import ROOT,save,Independent
from registro44 import load as flow
from estable44 import load
from optica44 import post
from comparar44 import prior


def thin(x):
    a = np.array(x)
    if not len(a):
        return dict(n=0)
    return dict(n=len(a),mean=float(np.mean(a)),p50=float(np.median(a)),p90=float(np.quantile(a,.90)))


def error(r,a,i):
    t = a['at'][i]-r['start']
    reference = a['m']['index']/r['fps']-r['start']
    truth = motion(t,r)-motion(np.array([reference]),r)
    return np.linalg.norm(a['delta'][i]-truth,axis=1)


def drift(r,z):
    if r['group'] not in ('parcial','control','supera'):
        return None
    t = z['at']-r['start']
    good = (z['support']>=.4)&(z['spread']<1.25)
    split = r['stop'] if r['group']!='control' else r['release']
    ix = good&(t>split+1.)
    f = post(z['rgb'],z['at']-z['m']['onset'],good)
    if f is None or ix.sum()<30 or np.ptp(t[ix])<3.:
        return None
    x = t[ix]-np.mean(t[ix])
    # Pendiente de ln(G/R) en la zona y tras descontar la falange.
    raw = np.median(np.log(z['rgb'][ix,:25,1].clip(.022,.99))-np.log(z['rgb'][ix,:25,0].clip(.022,.99)),1)
    return (x@np.column_stack((raw,f[ix,4]))/(x@x)).tolist()


def identity(r,e):
    scene = Independent(r)
    assert scene.target==r['target'] and scene.n==r['n'] and scene.glove==r['glove']
    time = e['onset']+.65-r['start']
    loc = np.array(e['contact'])-motion(np.array([time]),r)[0]
    i,j = np.floor((loc+.5)*r['width']/90.).astype(int)
    y,x = scene.owner.shape
    owner = int(scene.owner[j,i]) if 0<=i<x and 0<=j<y else -1
    return dict(correct=owner==scene.target,neighbor=owner>=0 and owner!=scene.target,
                distance=float(np.linalg.norm(loc-r['center'])),onset=abs(e['onset']-r['start']))


def audit(r):
    torch.set_num_threads(1)
    name = r['bank']
    z,a = load(name,r),flow(name,r)
    e = r['predictions']['44']['value']
    out = dict(key=r['key'],identity=identity(r,e) if e else None)
    if not z or not a:
        return out
    _,i,j = np.intersect1d(np.rint(a['at']*r['fps']),np.rint(z['at']*r['fps']),return_indices=True)
    u = a['support'][i]>=.35
    v = (z['support'][j]>=.40)&(z['spread'][j]<1.25)
    both = u&v
    lk,now = error(r,a,i),error(r,z,j)
    # Cuánto cambia la primera señal al volver a localizar al final.
    history = [np.asarray(x['audit']) for x in prior(name,r) if len(x.get('audit',()))>=6]
    if len(history)>=2:
        f,l = history[0],history[-1]
        _,ia,ib = np.intersect1d(np.rint(f[:,0]*r['fps']),np.rint(l[:,0]*r['fps']),return_indices=True)
        if len(ia)>=5:
            out['revision'] = np.median(abs(f[ia,1:]-l[ib,1:]),0).tolist()
    out.update(matched=len(i),lk=int(u.sum()),new=int(v.sum()),paired=int(both.sum()),
               lk_err=lk[both].tolist(),new_err=now[both].tolist(),all_new=now[v].tolist(),
               pause=drift(r,z))
    if v.any():
        out['motion'] = float(np.median(now[v]))
    return out


def summarize(data):
    ids = [d['identity'] for d in data if d.get('identity')]
    report = dict(videos=len(data),tracked=sum(bool(d.get('matched')) for d in data),
              center=dict(issued=len(ids),neighbor=sum(v['neighbor'] for v in ids),
                  correct=sum(v['correct'] for v in ids),distance=thin([v['distance'] for v in ids]),
                  onset=thin([v['onset'] for v in ids])))
    for k in ('matched','lk','new','paired'):
        report[k] = sum(d.get(k,0) for d in data)
    for k in ('lk_err','new_err','all_new'):
        report[k] = thin([v for d in data for v in d.get(k,[])])
    report['by_clip'] = thin([d['motion'] for d in data if 'motion' in d])
    for k in ('pause','revision'):
        table = [d[k] for d in data if d.get(k)]
        report[k] = [thin(abs(np.array(v))) for v in zip(*table)]
    return report


if __name__=='__main__':
    rows = json.loads((ROOT/'cierres.json').read_text())
    with ProcessPoolExecutor(int(os.getenv('NCPU','4'))) as pool:
        stats = list(pool.map(audit,rows))
    report = summarize(stats)
    print(report)
    save(ROOT/'espacial.json',report)
