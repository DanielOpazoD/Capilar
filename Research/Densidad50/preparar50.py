import json,sys,os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import torch
from base49 import ROOT as PRIOR
from banco50 import ROOT,verify
from extraer50 import rows
from rasgos50 import compute,load_track
from motor49 import decide
from examen49 import job as replay
from examenB45 import isolated

def read_one(task):
    name,folder,r = task
    torch.set_num_threads(1)
    z = load_track(folder/(r['key']+'.npz'))
    if name=='examen':
        r = replay((folder,r))
    if 'predictions' not in r:
        events,diag = decide(r['cuts']['10']['47'],z)
        r = dict(r,predictions={'49':isolated(events['49'],r)},diag=diag)
    p = r['predictions']['49']
    d = r['diag']
    lean = {k:r[k] for k in ('seed','key','variant','T','spec','fps','width','glove','start','n','sha256','crf')}
    lean.update(predictions={'49':p},score=d.get('indice',0.),reason=d['motivo'],checked=r.get('checked',0))
    with np.load(ROOT/('denso-'+name)/(r['key']+'.npz'),allow_pickle=False) as a:
        pack = compute(z,a) if 'values' in a else None
    return lean,pack

def prepare(name):
    jobs = list(rows(name))
    if name=='sensor':
        all_rows = json.loads((PRIOR/'sensor-resultado.json').read_text())
        assert [r['key'] for _,r in jobs]==[r['key'] for r in all_rows]
        jobs = [(f,q) for (f,r),q in zip(jobs,all_rows,strict=True)]
    with ProcessPoolExecutor(int(os.getenv('NCPU','5'))) as pool:
        pairs = list(pool.map(read_one,[(name,f,r) for f,r in jobs],chunksize=5))
    labels,features = zip(*pairs,strict=True)
    mask = np.array([i for i,item in enumerate(features) if item is not None])
    keys = features[mask[0]].keys()
    values = {k:np.stack([features[i][k] for i in mask]) for k in keys}
    np.savez(ROOT/(name+'.npz'),ix=mask,**values)
    (ROOT/(name+'.json')).write_text(json.dumps(labels,allow_nan=False,ensure_ascii=False))
    print(name,len(labels),values['x'].shape,flush=True)

def dataset(name):
    rows = json.loads((ROOT/(name+'.json')).read_text())
    with np.load(ROOT/(name+'.npz'),allow_pickle=False) as a:
        data = dict(a)
    return data,[rows[i] for i in data['ix']],rows

if __name__=='__main__':
    verify()
    for k in sys.argv[1:]:
        prepare(k)
