"""Comprobar la propuesta conjunta con gemelos ópticos y los mismos MP4."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
from conjunto27 import analyze
from evaluar26 import performance,read,q,error,group_by_scene
from optica27 import decompose
from perfil27 import restricted
from testigo27 import SPLIT,TAGS,CONFIG
from veto27 import SETS
from fisica import remaining,tissue

TYPES=('sangre','ambos','nulo','neutral','teñido')


def twin(i,kind,noise=.0015):
    """La misma huella en la yema. La falange sólo ve el borde del foco."""
    rng=np.random.default_rng(27511+i)
    t=np.arange(.20,15.,.08)
    t90=float(rng.uniform(1.,7.4))
    shape=float(rng.choice([.85,1.,1.7]))
    gamma=float(rng.uniform(1.65,2.75))
    pigment=float(rng.uniform(.02,.17))
    sat=float(rng.uniform(.78,.98))
    a=float(rng.uniform(.018,.036))
    path=float(rng.uniform(.85,1.15))
    v=tissue(.045,pigment,path,sat)
    diff=tissue(.045-a,pigment,path,sat)-v
    u=remaining(t[:,None,None],t90,shape)
    x,y=np.meshgrid(np.linspace(-.51,.51,5),np.linspace(-.48,.48,5))
    footprint=np.exp(-.5*((x/.49)**2+(y/.52)**2)).reshape(1,-1,1)
    x,y=np.meshgrid(np.linspace(-.76,.76,9),[1.36,1.79,2.20,2.62])
    tail=np.exp(-.5*((x/.52)**2+(y/.68)**2)).reshape(1,-1,1)
    truth=kind in ('sangre','ambos')
    rgb=tissue(.045-a*footprint[:,:,0]*u[:,:,0],pigment,path,sat) if truth else np.broadcast_to(v,(len(t),25,3))
    shaft=np.broadcast_to(v,(len(t),36,3))
    if kind in ('neutral','teñido','ambos'):
        tint=diff if kind=='teñido' else np.repeat(diff[1],3)
        rgb=rgb+footprint*u*tint
        shaft=shaft+tail*u*tint
    # Los dos nulos con brillo igualan la amplitud verde en el centro.
    frame=np.concatenate([rgb,shaft],axis=1)
    gain=np.exp(.055*np.sin(1.4*t[:,None,None])*[.75,1.,-.65])
    sensor=np.random.default_rng(279101+i*10+TYPES.index(kind))
    x=np.clip((frame*gain)**(1/gamma)+noise*sensor.standard_normal(frame.shape),0.,1.)*255
    obs=dict(t=t,aligned=x[:,:25],shaft=x[:,25:],tip=np.array([0,0,16]),xy=np.zeros((len(t),2)))
    return obs,dict(cfg=dict(t90=t90),control=not truth,group=i,variant=kind,amplitude=float(diff[1]),gamma=gamma)


def trial(i):
    trials=[]
    for name in TYPES:
        obs,r=twin(i,name)
        p=analyze(obs)
        p['previous']=restricted(decompose(obs)).get('optical')
        trials.append(dict(r,p=p))
    return trials


def stats(rows):
    out={}
    for tag in TYPES:
        data=[r for r in rows if r['variant']==tag]
        score=np.array([r['p'].get('explained',0.) for r in data])
        def slope(x):
            return round(float(np.polyfit(x,score,1)[0]),5) if np.ptp(score)>1.e-10 else 0.
        out[tag]=dict(joint=performance(data,'joint'),previous=performance(data,'previous'),
                      raw=q(score),p90=q(score,.9),slopeT=slope([r['cfg']['t90'] for r in data]),
                      slopeAmp=slope([r['amplitude'] for r in data]),
                      information=q([r['p'].get('information',0.) for r in data]),
                      gammaMAE=q([abs(r['gamma']-r['p']['gamma']) for r in data]))
    return out


def contrast(z):
    rows=read(z/SPLIT/'truth.jsonl',N)
    preds=read(z/SPLIT/'pred27.jsonl',N)
    for k,r in rows.items():
        if preds[k]['hash']!=r['hash']:
            raise ValueError('Registro alterado')
        r['p']=preds[k]
    common=[g for g in group_by_scene(rows.values())
            if all(g[k]['p'].get(m) is not None for k in TAGS for m in ['combined','noShaft'])]
    rng=np.random.default_rng(27500)
    n=len(common)
    idx=rng.integers(0,n,(10000,n))
    output={}
    changes=[]
    for k in TAGS:
        cases=[g[k] for g in common]
        delta=np.array([error(r,'combined')-error(r,'noShaft') for r in cases])
        changes.append(delta)
        output[k]=dict(full=performance(cases,'combined'),without=performance(cases,'noShaft'),
                       difference=round(float(np.mean(delta)),5),
                       ci=np.quantile(delta[idx].mean(1),[.025,.975]).round(5).tolist())
    gap=changes[1]-changes[2]
    output['sharedMinusUnrelated']=dict(difference=round(float(np.mean(gap)),5),
                                      ci=np.quantile(gap[idx].mean(1),[.025,.975]).round(5).tolist())
    return output


N=CONFIG[1]*CONFIG[2]


def summarize(z,s):
    _,n,m=CONFIG if s==SPLIT else SETS[s]
    rows=read(z/s/'truth.jsonl',n*m)
    p=read(z/(s+'-conjunto.jsonl'),n*m)
    earlier=read(z/(s+'-fisica.jsonl'),n*m)
    for k,r in rows.items():
        if p[k]['hash']!=r['hash'] or p[k]['hash']!=earlier[k]['hash']:
            raise ValueError('Observación distinta')
        r['p']=dict(p[k],previous=earlier[k].get('optical'))
    keep=[a for a in p.values() if 'rank' in a]
    return dict(joint=performance(list(rows.values()),'joint'),previous=performance(list(rows.values()),'previous'),
                n=len(keep),rank=q([a['rank'] for a in keep]),gamma=q([a['gamma'] for a in keep]),
                held=q([a['held'] for a in keep]))


def evaluate(z,out):
    with ProcessPoolExecutor(5) as pool:
        rows=[r for pairs in pool.map(trial,range(120),chunksize=4) for r in pairs]
    report=dict(twins=stats(rows),paired=contrast(z))
    for s in ['examen','interferencia','reto',SPLIT]:
        report[s]=summarize(z,s)
    (out/'Conjunto.json').write_text(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
    print('Testigos por columnas',report['examen'])


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:3]))
