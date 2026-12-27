"""Cada paquete de entrenamiento contiene solo píxeles BGR de simulaciones y blancos de aprendizaje."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
import time,os,sys,json
import numpy as np
from banco61 import ROOT,SETS,pool_init
from pixeles61 import observe

def read(part):
    name,s=part
    folder=ROOT/name
    meta=folder/f'{s}.json'
    for _ in range(1200):
        if meta.is_file() and meta.stat().st_size>50:break
        time.sleep(1)
    rows=json.loads(meta.read_text())['rows']
    clips=[]
    for j,r in enumerate(rows):
        path=folder/'clips'/(r['key']+'.mp4')
        assert sha256(path.read_bytes()).hexdigest()==r['sha']
        obs,r['reason']=observe(path)
        if obs is None:continue
        r.update(onset=obs['onset'],at=obs['at'])
        clips.append((j,obs))
    return rows,clips

def pack(jobs,pool,out,train):
    a=[];allrows=[];ids=[]
    for rows,items in pool.map(read,jobs):
        ids.extend(len(allrows)+j for j,_ in items)
        a.extend(obs for _,obs in items)
        allrows.extend(rows)
    arrays={k:np.stack([z[k] for z in a]) for k in ('x','q','rest','support')}
    arrays['index']=np.asarray(ids)
    assert arrays['x'].shape==(len(a),64,24,12,3)
    targets=np.asarray([allrows[j]['T'] or -1 for j in ids],'f')
    np.savez_compressed(out.with_suffix('.npz'),**arrays)
    out.with_suffix('.json').write_text(json.dumps(allrows))
    if train:
        tmp=out.parent/(out.name+'.batch.npz')
        np.savez_compressed(tmp,x=arrays['x'],y=targets)
        tmp.replace(out.parent/(out.name+'.gpu.npz'))
    print(out.name,len(allrows),len(ids),round(time.monotonic()-START,1),flush=True)

if __name__=='__main__':
    START=time.monotonic()
    with ProcessPoolExecutor(int(os.getenv('NCPU','4')),initializer=pool_init) as p:
        for name in sys.argv[1:]:
            start,n=SETS[name]
            batch=40 if name=='entrena' else n
            for i in range(0,n,batch):
                out=ROOT/(name+str(i//batch))
                pack([(name,s) for s in range(start+i,start+min(i+batch,n))],p,out,name=='entrena')
