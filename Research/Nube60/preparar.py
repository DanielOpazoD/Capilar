"""Empaquetar únicamente arreglos de desarrollo sintético. Sin identificadores ni imágenes."""
from pathlib import Path
from hashlib import sha256
import json,shutil
import numpy as np
from banco60 import ROOT
from preparar60 import read
from arbol60 import fold,evidence,load
from distribucion60 import prepare
from elegido60 import tag

HERE=Path(__file__).resolve().parent
STAGE=ROOT/'cloud'/'entrada'
def pack():
    data=read()
    nets=load('curva60')
    p=fold(data['y'])
    out=STAGE
    out.mkdir(exist_ok=True,parents=True)
    manifest=dict(files={},hands=[],seal=tag())
    def save(name,d):
        assert all(isinstance(v,np.ndarray) and v.dtype.kind in 'biuf' and np.isfinite(v).all() for v in d.values())
        np.savez_compressed(out/name,**d)
        manifest['files'][name]=sha256((out/name).read_bytes()).hexdigest()
    with np.load(ROOT/'fuera-0.npz',allow_pickle=False) as z:
        assert np.array_equal(data['key'],z['key'])
        qa,qb=z['a'],z['b']
    y=data['y']
    assert len(y)==12587 and min(y[:,0])>=1560001 and max(y[:,0])<1610001
    for i in range(5):
        m=p==i
        assert not set(y[m,0])&set(y[~m,0])
        manifest['hands'].append(len(set(y[m,0])))
        c=data['times'][m]
        save(f'datos-{i}.npz',dict(a=prepare(data['a'][m],c),b=prepare(data['b'][m],c),
           f=evidence(c,data['f'][m]),base=c[:,0],t90=y[m,1],prior=y[m,3],event=y[m,2],
           ref_a=qa[m],ref_b=qb[m]))
        save(f'red-{i}.npz',{k[1:]:v for k,v in nets.items() if k.startswith(str(i))})
    for name in ('capas.py','Dockerfile'):
        shutil.copyfile(HERE/name,out/name)
    assert sum(manifest['hands'])==2276
    manifest['worker']=sha256((out/'capas.py').read_bytes()).hexdigest()
    manifest['id']=sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest()
    (out/'manifest.json').write_text(json.dumps(manifest,sort_keys=True))
    names=set(manifest['files'])|{'capas.py','Dockerfile','manifest.json'}
    assert set(p.name for p in out.iterdir())==names
    print('Matrices preparadas',len(y),manifest['hands'],sum(f.stat().st_size for f in out.iterdir()),manifest['id'])
if __name__=='__main__':
    pack()
