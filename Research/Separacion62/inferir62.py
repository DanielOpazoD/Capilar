"""Lecturas conjuntas, reconstrucción y mapas auxiliares. El lector recibe solo píxeles del video."""
from hashlib import sha256
from pathlib import Path
import json
import numpy as np
import torch
from trabajo62 import read_model
from lectura61 import summary,optical,choose,make_event
import resolver61 as old

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'build/r62'
OUT=HERE.parents[2]/'outputs/Capilar-62'
LEGACY=json.loads((old.HERE/'Politica.json').read_text())['selected']
assert LEGACY['family']=='temporal'
GROUPS={'temporal':(0,),'optica':(1,),'geometria':(2,),'fisica':(1,2),'originales':(0,1,2),'revision':(3,),'dos3D':(2,3),'todas':(0,1,2,3)}

def weights(modes=(0,1,2,3)):
    return [ROOT/'gpu'/(f'fin{j}-{k}.npz' if j<3 else f'rev{k}-0.npz') for j in modes for k in range(3)]

def guard(z):
    return optical(**{k:z[k] for k in ('x','q','rest','support')})

def prior(x,device):
    return old.read_net(x,old.weights()[:4],device)

def inherit(rows,z,g,raw):
    return old.combine(rows,z,summary(raw),g,LEGACY)

@torch.inference_mode()
def forward(x,paths,device='cpu',batch=32,ablate='',maps=False):
    # La segunda vista invierte también el signo del giro horizontal.
    assert x.ndim==5 and x.shape[1:]==(64,24,12,3) and x.dtype==np.uint8
    all_out=[]
    for path in paths:
        net=read_model(path,2 if path.stem.startswith('rev') else int(path.stem[3])).to(device).eval()
        chunks=[]
        for i in range(0,len(x),batch):
            a=torch.as_tensor(x[i:i+batch],device=device)
            s,l,d,r,m=net(torch.cat((a,a.flip(3))),ablate=ablate)
            def both(v):return torch.stack(v.chunk(2)).mean(0)
            p=both(s.softmax(1)*l.sigmoid()[:,None])
            u,v=(r/r.new_tensor([8.,10.,2.])).chunk(2)
            pose=.5*(u+v*v.new_tensor([-1.,1.,1.]))
            fields=m.chunk(2)
            f=.5*(fields[0]+fields[1].flip(4))
            # Se conservan 4 curvas agregadas del pulpejo y la pose. Mapas solo para inspección.
            item=dict(p=p,d=both(d),r=pose,f=f[:,:,:,:4].mean((3,4,5)))
            if maps:item['maps']=f
            chunks.append({k:y.cpu().numpy() for k,y in item.items()})
        all_out.append({k:np.concatenate([t[k] for t in chunks]) for k in chunks[0]})
        del net
    out={k:np.stack([z[k] for z in all_out]) for k in all_out[0]}
    assert all(np.isfinite(v).all() for v in out.values())
    assert (out['p']>=0).all() and (out['p'].sum(2)<1.0001).all()
    return out

def fields(pred,label):
    ids=[3*j+k for j in GROUPS[label] for k in range(3)]
    return {k:v[ids] for k,v in pred.items() if k in ('p','d','r','f')}

def read_bank(name):
    rows=json.loads((ROOT/(name+'.json')).read_text())
    with np.load(ROOT/(name+'.npz'),allow_pickle=False) as f:z=dict(f)
    assert np.array_equal(z['index'],[i for i,r in enumerate(rows) if r['reason']=='ok'])
    return rows,z

def ensure61():
    if old.seal()!=(old.HERE/'candado.sha256').read_text().strip():
        raise ValueError('Cambió la referencia de 61.')

def save(f,v):
    f.write_text(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False)+'\n')

def digest(p):return sha256(p.read_bytes()).hexdigest()

def signature():
    h=sha256(old.seal().encode())
    locked=['banco62.py','relieve62.py','mundo62.py','separador62.py','trabajo62.py','inferir62.py',
            'decision62.py','revision62.py','frontera62.py','intervencion62.py','calibrar62.py','evaluar62.py','laboratorio62.py','Plan.md','Politica.json']
    for f in [HERE/n for n in locked]+weights():
        h.update(f.name.encode()+b'\0'+sha256(f.read_bytes()).digest())
    return h.hexdigest()

def check():
    ensure61()
    if signature()!=(HERE/'candado.sha256').read_text().strip():
        raise ValueError('Cambió el experimento de 62.')
