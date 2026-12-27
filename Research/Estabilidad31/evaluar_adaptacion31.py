"""Elección por familia, calibración separada y examen de la política de dos ventanas."""
from pathlib import Path
import json
import csv
import sys
from hashlib import sha256
import joblib
import numpy as np
import torch
from sklearn.model_selection import GroupKFold
from evaluar26 import read
from evaluar30 import describe,intervals
from evaluar31 import compare
from datos31 import verify_digest
from prolongar31 import SPLITS,design
from adaptar31 import MODELS,observe,train,weight,blend,load
from elegir31 import save

ARMS=('old','short','long','fixed','main')


def data(b,d,s):
    _,n,m=SPLITS[s]
    truth=read(d/s/'truth.jsonl',n*m)
    with np.load(d/(s+'.npz')) as f:
        ids=f['keys'].tolist()
        if len(set(ids))!=len(ids) or f['hashes'].tolist()!=[truth[k]['hash'] for k in ids]:
            raise ValueError('Huellas incompatibles')
        if not np.array_equal(f['short'][:,:,107:114],f['long'][:,:,107:114]):
            raise ValueError('Se alteró el seguimiento')
        p=observe(b,d,f['short'],f['long'],f['available'],True)
    y=np.array([truth[k]['cfg']['t90'] if not truth[k]['control'] else 0. for k in ids])
    groups=np.array([truth[k]['group'] for k in ids])
    return truth,ids,p,y,groups


def choose(b,d):
    _,_,p,y,groups=data(b,d,'entrenaL')
    keep=p['active']&p['ok']&(y>0.)
    x=p['x'][keep]
    y=y[keep]
    g=groups[keep]
    t0,t1=x[:,:2].T
    table={}
    for name in MODELS:
        w=np.empty(len(y))
        seen=np.zeros(len(y),int)
        for a,v in GroupKFold(n_splits=6).split(x,groups=g):
            if set(g[a])&set(g[v]):
                raise ValueError('Familia compartida')
            w[v]=weight(train(name,x[a],y[a]),x[v])
            seen[v]+=1
        if not (seen==1).all():
            raise ValueError('Validación cruzada incompleta')
        pred=t0+w*(t1-t0)
        e=abs(pred-y)
        parts=(y<6.,(y>=6.)&(y<8.),y>=8.)
        scores=[float(e[mask].mean()+(e[mask]>=.5).mean()) for mask in parts]
        table[name]=dict(n=len(y),hits=int((e<.50).sum()),mae=float(e.mean()),loss=float(np.mean(scores)),
                         hitsByBand=[int((e[mask]<.50).sum()) for mask in parts])
    # El peso constante es el comparador. El candidato debe depender del archivo.
    best=min(MODELS[1:],key=lambda k:table[k]['loss'])
    model=train(best,x,y)
    fixed=train('fijo',x,y)
    save(d/'comparacionL.json',dict(selected=best,folds=6,table=table,
                                  constant=float(weight(fixed,x[:1])[0])))
    with (d/'mezcla31.joblib').open('xb') as f:
        joblib.dump(model,f,compress=3)
    print('Elegido',best,table[best],flush=True)


def calibrate(b,d):
    _,_,p,y,g=data(b,d,'calibraL')
    model=joblib.load(d/'mezcla31.joblib')
    pred,scale,w=blend(model,p)
    ok=p['active']&(y>0.)
    rng=np.random.default_rng(31828)
    err=np.abs(y-pred)/scale
    values=sorted(float(rng.choice(err[(g==i)&ok])) for i in np.unique(g[ok]))
    rank=int(np.ceil(.90*(len(values)+1)))
    if rank>len(values) or len(values)<25:
        raise ValueError('No hay suficientes familias para calibrar')
    save(d/'ajuste31.json',dict(factor=values[rank-1],families=len(values),rank=rank,
                                accepted=int(ok.sum()),model=model[0]))


def verify(d,b):
    seeds=set()
    noise=set()
    hashes=set()
    keys=set()
    for folder in [*(b.parent/f'r{i}' for i in range(26,30)),b,b.parent/'r30b',d]:
        for f in folder.glob('*/truth.jsonl'):
            if f.parent.name in SPLITS:
                continue
            with f.open() as src:
                for r in map(json.loads,src):
                    seeds.add(r['cfg']['seed'])
                    hashes.add(r.get('hash'))
                    keys.add(r['key'])
                    noise.add(r.get('noiseSeed'))
    for s,(_,n,m) in SPLITS.items():
        family={}
        rows=read(d/s/'truth.jsonl',n*m)
        for exp in design(s):
            r=rows[exp['key']]
            if any(r[k]!=v for k,v in exp.items()):
                raise ValueError('Escena alterada')
            seed=r['cfg']['seed']
            if r['key'] in keys or r['noiseSeed'] in noise or r['hash'] in hashes or seed in seeds:
                raise ValueError('Escena o archivo repetido')
            if family.setdefault(r['group'],seed)!=seed or len(r['truthXY'])!=24*r['cfg']['fps']:
                raise ValueError('Anatomía o duración incorrecta')
            if sha256((d/s/'clips'/(r['key']+'.mp4')).read_bytes()).hexdigest()!=r['hash']:
                raise ValueError('Archivo alterado')
            keys.add(r['key'])
            noise.add(r['noiseSeed'])
            hashes.add(r['hash'])
        if len(set(family.values()))!=n:
            raise ValueError('Familias repetidas')
        seeds.update(family.values())


def examine(b,d,out,manifest):
    verify_digest(d,manifest/'adaptacion31.sha256')
    verify(d,b)
    model,params=load(d)
    fixed=json.loads((d/'comparacionL.json').read_text())['constant']
    bank,ids,p,y,group=data(b,d,'examenL')
    pred,scale,w=blend(model,p)
    ix={k:i for i,k in enumerate(ids)}
    for k,r in bank.items():
        i=ix.get(k)
        r.update(group=('examenL',r['group']),tracked=i is not None,interval=None,weight=None,
                 available=False,T=None if r['control'] else r['cfg']['t90'],**dict.fromkeys(ARMS))
        if i is None or not p['active'][i]:
            continue
        a,c=float(p['short'][i]),float(p['long'][i])
        t=float(pred[i])
        rad=float(scale[i]*params['factor'])
        if not min(a,c)-1.e-8<=t<=max(a,c)+1.e-8:
            raise ValueError('Tiempo fuera de las ventanas')
        r.update(old=float(p['old'][i]),short=a,long=c,fixed=a+fixed*(c-a),main=t,
                 interval=[max(0.,t-rad),t+rad],weight=float(w[i]),available=bool(p['ok'][i]))
    rows=list(bank.values())
    pos=[r for r in rows if not r['control']]
    groups={'total':rows,'short':[r for r in pos if r['T']<6.],
            'medium':[r for r in pos if 6.<=r['T']<8.],'long':[r for r in pos if r['T']>=8.],
            'camera':[r for r in rows if r['cameraShift']]}
    summary={name:{k:describe(t,k) for k in ARMS} for name,t in groups.items()}
    paired={}
    for name,t in groups.items():
        sel=[r for r in t if not r['control']]
        paired[name]={k:compare(sel,k,'main') for k in ('short','long','fixed')}
    analysis=dict(summary=summary,paired=paired,intervals={key:intervals(t) for key,t in groups.items()},
                  fallback=sum(r['main'] is not None and not r['available'] for r in pos),
                  weights={name:np.quantile([r['weight'] for r in t if not r['control'] and r['weight'] is not None],
                           [.10,.50,.90]).tolist() for name,t in groups.items()})
    out.mkdir(parents=True,exist_ok=True)
    with (out/'Adaptacion.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['id','familia','variante','control','T90_simulado_s','seguimiento','referencia_larga',
                         'peso_tardio','T30_14','T31_14','T31_24','T_fijo','T_adaptado','inferior_s','superior_s','sha256'])
        for r in rows:
            writer.writerow([r['key'],r['group'][1]+1,r['variant'],int(r['control']),r['T'],int(r['tracked']),
                             int(r['available']),r['weight'],*(r[k] for k in ARMS),*(r['interval'] or [None,None]),r['hash']])
    (out/'Adaptacion.json').write_text(json.dumps(analysis,indent=2,allow_nan=False)+'\n')
    return analysis


if __name__=='__main__':
    torch.set_num_threads(2)
    b,d=map(Path,sys.argv[1:3])
    manifest=Path(sys.argv[5]) if len(sys.argv)>5 else Path(__file__).parent
    verify_digest(b,Path(__file__).resolve().parents[1]/'Ritmo30/congelado30.sha256')
    verify_digest(d,manifest/'congelado31.sha256')
    op=sys.argv[3]
    if op=='entrenar':
        choose(b,d)
    elif op=='calibrar':
        calibrate(b,d)
    elif op=='evaluar':
        result=examine(b,d,Path(sys.argv[4]),manifest)
        for k,v in result['summary']['total'].items():
            print(k,v['read'],v['hits'],v['mae'],v['fp'])
    else:
        raise ValueError('Tarea desconocida')
