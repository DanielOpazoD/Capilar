"""Material de aprendizaje. La extracción no conoce T, fase, luz, mano ni condición."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from collections import Counter
import numpy as np
import json,os,sys,time
from banco55 import BANK,ROOT,HERE,files,pool_init,verify,EXAMS
from registro55 import sample
from banco45 import load_track
from observar48 import checkpoint
from banco54 import ROOT as PRIOR,BANK as LAST
from desfase54 import SECOND,DIR2
from onda54 import DIR,HANDS
from replica54 import NEW,batch

def stored(k):
    prefix = 'auditoria-' if k in NEW else ('resultados-' if k=='piloto' else 'orden-')
    folder = batch(k)[1] if k in NEW else LAST[k][0]
    data = json.loads((PRIOR/f'{prefix}{k}.json').read_text())['rows']
    return [(folder,r) for r in data]

def videos(name):
    if name in ('base','anteriores','curso'):
        from muestras54 import origin
        a,lookup,b = origin(name)
        for r in a:
            m = r['reader']
            times = [float(b['at'][i]) for i in m['ix']] if b is not None else [p['at'] for p in m['calls']]
            yield lookup[r['key']],r,times
    elif name=='frentes':
        for folder,people in ((DIR,HANDS),(DIR2,SECOND)):
            for i in people:
                for r in json.loads((folder/f'{i}.json').read_text()):
                    yield folder,r,[]
    elif name=='desarrollo':
        for k in (*LAST,*NEW):
            for f,r in stored(k):
                yield f,r,[p['at'] for p in r['reader']['calls']]
    else:
        raise ValueError(name)

def extract(job):
    folder,key,ts,extend = job
    z = load_track(folder/(key+'.npz'))
    if not z:
        return []
    end = checkpoint(z)
    if end is not None and not any(abs(a-end)<1.e-7 for a in ts):
        ts.append(end)
    # Incluir una exposición de longitud independiente de la verdad programada.
    if end and extend:
        at = z['m']['onset']+4.6+4.9*int(key[-5:],16)/(16**5)
        if all(abs(at-a)>.4 for a in ts):
            ts.append(at)
    ans = []
    for at in ts:
        pair = sample(z,at)
        if pair:
            ans.append((at,z['m']['onset'],*pair))
    return ans

def prepare(name,pool):
    start = time.monotonic()
    rows = list(videos(name))
    assert len(rows)==len(set(r['key'] for f,r,ts in rows))
    seen = {r['seed'] for f,r,ts in rows}
    for _,ids in BANK.values():
        assert not seen.intersection(ids)
    shots = []
    labels = []
    calls = []
    for j in range(0,len(rows),300):
        small = rows[j:j+300]
        jobs = [(f,r['key'],list(ts),name!='desarrollo') for f,r,ts in small]
        for (_,r,ts),obs in zip(small,pool.map(extract,jobs,chunksize=8),strict=True):
            for at,onset,a,b in obs:
                ix = next((i for i,x in enumerate(ts) if abs(at-x)<1.e-6),-1)
                # La etiqueta se calcula después del muestreo.
                ok = bool(r['T'] and at+1.e-7>=r['T']+r['start'])
                y = r['T'] or 0.
                labels.append([r['seed'],r['key'],at,ix,y,int(ok),int(r['group']=='retoma'),
                              int(r.get('spec',False)),(('onda' if r.get('wave') else 'uniforme') if name=='frentes' else r.get('variant','otro')),onset-r['start'],len(obs)])
                shots.append(a)
                calls.append(b)
    out = ROOT/(name+'.npz')
    np.savez(out,rgb=np.asarray(shots),aux=np.asarray(calls),labels=json.dumps(labels))
    print(name,len(seen),len(rows),len(set(t[1] for t in labels)),len(labels),sum(t[5] for t in labels),
         round(time.monotonic()-start,1),flush=True)

def data(k):
    with np.load(ROOT/f'{k}.npz') as f:
        return f['rgb'],f['aux'],json.loads(str(f['labels']))

if __name__=='__main__':
    verify()
    with ProcessPoolExecutor(int(os.getenv('NCPU','3')),initializer=pool_init) as pool:
        for k in sys.argv[1:]:
            prepare(k,pool)
