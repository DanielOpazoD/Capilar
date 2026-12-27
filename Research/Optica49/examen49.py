"""Examen bloqueado. Evaluación por video, con lectura física de cada cierre de 49."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
import json,os,sys,tempfile,time
import numpy as np
import torch
from base49 import ROOT,HERE,TEST,records,save,verify_groups
from examenC48 import sealed as previous
from examen48 import load_track,identity,isolated
from motor49 import decide,weights,ARMS
from lector49 import run,decode,initial_frame,matches
from referencia36 import cut

def sealed():
    previous()
    verify_groups()
    for line in (HERE/'codigo.sha256').read_text().splitlines():
        digest,path = line.split()
        assert sha256((HERE/path).read_bytes()).hexdigest()==digest,path
    for line in (HERE/'modelos.sha256').read_text().splitlines():
        weights(Path(line.split()[1]).stem)

def replay(path,e,fps):
    n = round(e['at']*fps)+1
    with tempfile.TemporaryDirectory() as tmp:
        q = Path(tmp)/'corte.mp4'
        cut(path,q,n)
        sample = decode(q)
        assert len(sample[0])==n
        out,_ = run(*sample,initial_frame(q))
        assert matches(out['49'],e),(path,e,out['49'])
    return n

def job(item):
    torch.set_num_threads(1)
    folder,r = item
    path = folder/'clips'/(r['key']+'.mp4')
    assert sha256(path.read_bytes()).hexdigest()==r['sha256']
    z = load_track(folder/(r['key']+'.npz'))
    old = r['cuts']['10']['47']
    events,h = decide(old,z,diagnostic=True)
    e = events['49']
    assert set(events)==set(ARMS)
    prev = events['48T']
    assert bool(prev)==bool(events['49T'])
    assert not prev or (e and prev['at']==events['49T']['at'] and e['at']<=prev['at']+1.e-7)
    frames = 0
    if e:
        assert e['instant']<=e['at']+1.e-7 and e['at']-e['onset']<=10.+1.e-7
        assert e['at']<=r['start']+10.+1.e-7
        frames = replay(path,e,r['fps'])
        if e['branch']=='óptica 49':
            assert min(h['margen'])>=.95
            without = {k:v for k,v in z.items() if not k.startswith('rest')}
            assert decide(None,without)[0]['49'] is None
        if z:
            changed = dict(z,rgb=z['rgb'].copy())
            changed['rgb'][z['at']>e['at']+1.e-7] = np.nan
            assert matches(decide(old,changed)[0]['49'],e)
    pred = {k:isolated(v,r) for k,v in events.items()}
    return dict(r,predictions=pred,diag=h,source=folder.name,checked=frames,
                site=identity(r,e) if e else None)

def evaluate(name):
    sealed()
    start = time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','7'))) as pool:
        rows = []
        for i,v in enumerate(pool.map(job,records(TEST[name]),chunksize=4),1):
            rows.append(v)
            if i%240==0:
                print(name,i,round(time.monotonic()-start,1),flush=True)
    save(ROOT/(name+'-resultado.json'),rows)
    print(name,len(rows),'listo',flush=True)

def read(name):
    return json.loads((ROOT/(name+'-resultado.json')).read_text())

if __name__=='__main__':
    for k in sys.argv[1:] or TEST:
        evaluate(k)
