"""Operaciones del estudio. Nunca pasa columnas del simulador a la red."""
from hashlib import sha256
from pathlib import Path
import json
import os
import time
import numpy as np
import torch
from lectura61 import raw,families,summary,optical,choose,make_event
from evaluar61 import joint,analyze,passes
from huella61 import falsify

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'build/r61'
NAMES=['ajuste','examen','estres','replica']
MODELS=([f'fin{j}-{k}.npz' for j in range(3) for k in range(4)]+
        [f'duo{j}-{k}.npz' for j in range(3) for k in range(2)])
DEVICE='mps' if torch.backends.mps.is_available() else 'cpu'

def read_bank(name):
    z=ROOT/(name+'0')
    rows=json.loads(z.with_suffix('.json').read_text())
    with np.load(z.with_suffix('.npz'),allow_pickle=False) as f:
        bank={k:f[k] for k in f.files}
    return rows,bank

def weights():
    return [ROOT/'gpu'/k for k in MODELS]

def read_net(clips,models,device=DEVICE):
    p=np.concatenate([raw(clips,[f],device) for f in models])
    assert np.isfinite(p).all() and (p>=0).all() and (p.sum(2)<1.0001).all()
    return p

def observe_set(data,f):
    p=read_net(data['x'],f)
    options=families(p[:12])
    options['pares']=summary(p[12:])
    guard=optical(**{k:data[k] for k in ('x','q','rest','support')})
    return p,options,guard

def allow(why):
    # Un segundo lector no puede levantar las exclusiones explícitas de seguridad.
    return ('veto' not in why and why not in {'saturación','fuera del tramo observado','huella final incompatible',
           'recuperación sin corroborar','estado incompatible con el cierre','borde'})

def candidates(rows,z,method,guards,policy):
    mask=choose(method,guards,policy)
    return [(int(i),j) for j,i in enumerate(z['index']) if mask[j] and not rows[i]['base'] and allow(rows[i]['why'])]

def combine(rows,z,method,guards,policy):
    out=[r['base'] for r in rows]
    for i,j in candidates(rows,z,method,guards,policy):
        out[i]=make_event(rows[i],method,j)
        assert out[i]['t90']<=out[i]['at']-out[i]['onset']<=10.
    return out

def groups(rows,z,pred):
    y=np.array([rows[i]['T'] or -1 for i in z['index']])
    target=y>=6.
    negative=y<0
    # Diagnóstico sin abstención. No confundir con rendimiento del lector.
    def rate(p):
        v=summary(p)
        return dict(maeSlow=float(abs(v['estimate'][target]-y[target]).mean()),
                    hitSlow=int((abs(v['estimate'][target]-y[target])<.5).sum()),slow=int(target.sum()),
                    confidenceSlow=float(v['event'][target].mean()),
                    confidenceNegative=float(v['event'][negative].mean()))
    return {'desdeCero':rate(pred[[0,2,4,6,8,10]]),'preentrenadas':rate(pred[[1,3,5,7,9,11]]),
            'sinAumentoFuerte':rate(pred[[0,1,4,5,8,9]]),'conAumentoFuerte':rate(pred[[2,3,6,7,10,11]]),
            'pares':rate(pred[12:]),'conjunto':rate(pred[:12])}

def save(f,data):
    f.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2)+'\n')

def seal():
    base=sha256()
    locked=['banco61','pixeles61','extraer61','red61','sintetico61','secuencia61','gemelos61','dual61',
             'seguridad61','parejas61','lectura61','evaluar61','resolver61','huella61','calibrar61','laboratorio61']
    for f in [HERE/(k+'.py') for k in locked]+weights()+[HERE/'Plan.md',HERE/'Politica.json']:
        base.update(f.name.encode()+b'\0'+sha256(f.read_bytes()).digest())
    return base.hexdigest()

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def invalidate(x):
    # Controles negativos con los mismos histogramas o la misma iluminación.
    rng=np.random.default_rng(610019)
    yield 'desorden',x[:,rng.permutation(64)]
    frozen=x.copy()
    frozen[:,:,:16]=x[:,32:33,:16]
    yield 'congelado',frozen
    swapped=x.copy()
    swapped[:,:,16:]=np.roll(x[:,:,16:],17,axis=0)
    yield 'otraFalange',swapped

def challenge(rows,z,policy,options,guard):
    key=policy['family']
    m=options[key]
    ids=candidates(rows,z,m,guard,policy)
    if not ids:return {}
    idx=[j for _,j in ids]
    files=weights()
    files=files[12:] if key=='pares' else (files[:12] if key=='conjunto' else files[
          4*['temporal','atencion','optica'].index(key):4*(['temporal','atencion','optica'].index(key)+1)])
    report={}
    # Una referencia ajena procede de la siguiente mano del banco, no de otro video del mismo grupo.
    donor=[]
    for pos in idx:
        d=(pos+17)%len(z['index'])
        while rows[z['index'][d]]['seed']==rows[z['index'][pos]]['seed']:d=(d+1)%len(z['index'])
        donor.append(d)
    for kind,x in invalidate(z['x'][idx]):
        if kind=='otraFalange':x[:,:,16:]=z['x'][donor,:,16:]
        g=optical(x,z['q'][idx],z['rest'][idx],z['support'][idx])
        v=summary(read_net(x,files))
        report[kind]=dict(n=len(idx),survive=int(choose(v,g,policy).sum()),
                     medianScore=float(np.median(v['score'])))
    return report

def main(name,run_challenge=True):
    assert name in NAMES[1:]
    locked=(HERE/'candado.sha256').read_text().strip()
    assert seal()==locked
    start=time.monotonic()
    policy=json.loads((HERE/'Politica.json').read_text())['selected']
    rows,z=read_bank(name)
    pred,opts,g=observe_set(z,weights())
    p=opts[policy['family']]
    out=combine(rows,z,p,g,policy)
    table=analyze(rows,out)
    table['raw']=groups(rows,z,pred)
    table['eligible']=int(g['ok'].sum())
    table['candado']=locked
    table['inputs']=dict(meta=digest(ROOT/(name+'0.json')),pixels=digest(ROOT/(name+'0.npz')))
    table['seconds']=time.monotonic()-start
    if run_challenge:
        table['falsacion']=challenge(rows,z,policy,opts,g)
        if any(v['survive'] for v in table['falsacion'].values()):table['pass']=False
    assert seal()==locked
    examples=[]
    for i,j in candidates(rows,z,p,g,policy):
        r=rows[i]
        examples.append(dict(key=r['key'],T=r['T'],kind=r['kind'],why=r['why'],old=r['base'],new=out[i],
                         score=float(p['score'][j]),event=float(p['event'][j]),sd=float(p['sd'][j])))
    save(ROOT/(name+'-adicionales.json'),examples)
    np.save(ROOT/(name+'-salida.npy'),pred)
    save(HERE/(name+'.json'),table)
    print(name,round(table['seconds'],1),table['total']['added'],table['pass'],flush=True)

if __name__=='__main__':
    import sys
    torch.set_num_threads(2)
    for name in sys.argv[1:]:main(name)
