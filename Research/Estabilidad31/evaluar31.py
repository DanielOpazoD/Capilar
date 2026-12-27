"""Evaluación cerrada. Cada familia es la unidad de remuestreo, también en las réplicas."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys
import numpy as np
import torch
from banco31 import EXAM
from datos31 import material,verify_digest
from evaluar30 import describe,hit,error,intervals
from predecir31 import capture,outputs,time_point,parameters

ARMS=('old','testigo','pareado','escala','main')


def readbank(b,d,s):
    if s not in EXAM:
        raise ValueError('Banco ajeno al examen')
    truth,ids,x=material(d,s)
    p=capture(b,d,x)
    out=outputs(p,parameters(d,31))
    values={k:time_point(p[k],'esperanza') for k in ARMS[1:-1]}
    indices={k:i for i,k in enumerate(ids)}
    for key,r in truth.items():
        i=indices.get(key)
        r.update(group=(s,r['group']),series=s,T=None if r['control'] else r['cfg']['t90'],
                 tracked=i is not None,interval=None,oldInterval=None,**dict.fromkeys(ARMS))
        if i is None:
            continue
        if bool(p['gate'][i])!=(out[i] is not None):
            raise ValueError('Cambió la admisión de un video')
        if not p['gate'][i]:
            continue
        old=float(p['old'][i])
        h=float(p['rad30'][i])
        r.update(old=old,main=out[i]['t90_s'],interval=out[i]['intervalo_s'],
                 oldInterval=[max(0.,old-h),old+h],**{k:float(t[i]) for k,t in values.items()})
        if any(not np.isfinite(r[k]) or r[k]<=0 for k in ARMS):
            raise ValueError('Tiempo inválido')
    return truth


def boot(groups,seed=31301,count=10000):
    rng=np.random.default_rng(seed)
    series=np.array([g[0] for g in groups])
    w=np.zeros((count,len(groups)),np.int16)
    for s in sorted(set(series)):
        idx=np.flatnonzero(series==s)
        w[:,idx]=rng.multinomial(len(idx),np.full(len(idx),1/len(idx)),size=count)
    return w


def ci(x):
    return [float(n) for n in np.nanquantile(x,[.025,.975])]


def compare(rows,a,c):
    groups=defaultdict(list)
    for r in rows:
        groups[r['group']].append(r)
    def stats(g):
        use=[r for r in g if r[a] is not None]
        return [len(g),len(use),sum(int(hit(r,c))-int(hit(r,a)) for r in use),
                sum(error(r,c)-error(r,a) for r in use)]
    data=np.array([stats(g) for g in groups.values()])
    n,m,h,e=(boot(list(groups))@data).T
    gained=sum(hit(r,c) and not hit(r,a) for r in rows)
    lost=sum(hit(r,a) and not hit(r,c) for r in rows)
    return dict(gained=gained,lost=lost,deltaYield95=ci(h/n),
                deltaAccuracy95=ci(h/m),deltaMAE95=ci(e/m))


def resampled_q(data,weights,q):
    # Cuantil lineal idéntico a repetir los valores según sus multiplicidades.
    order=np.argsort(data)
    ans=[]
    for i in range(0,len(weights),400):
        counts=weights[i:i+400,order].cumsum(axis=1,dtype='i')
        z=q*(counts[:,-1]-1)
        left=(counts<=np.floor(z)[:,None]).sum(1)
        right=(counts<=np.ceil(z)[:,None]).sum(1)
        f=z-np.floor(z)
        ans.append((1.-f)*data[order[left]]+f*data[order[right]])
    return np.concatenate(ans)


def repetitions(pairs):
    def group_stats(g):
        flips=[(a,b) for a,b in g if (a['main'] is None)!=(b['main'] is None)]
        both=[(a,b) for a,b in g if a['main'] is not None and b['main'] is not None]
        return dict(n=len(g),both=len(both),changes=len(flips),neither=len(g)-len(flips)-len(both),
                    lostTracking=sum(not (a['tracked'] and b['tracked']) for a,b in flips))
    pos=[(a,b) for a,b in pairs if not a['control']]
    ctrl=[(a,b) for a,b in pairs if a['control']]
    use=[(a,b) for a,b in pos if a['main'] is not None and b['main'] is not None]
    groups=sorted({a['group'] for a,b in pos})
    idx={g:i for i,g in enumerate(groups)}
    w=boot(groups,31331)[:,[idx[a['group']] for a,b in use]]
    if w.sum(1).min()<=0:
        raise ValueError('Sin repeticiones admitidas')
    stats={}
    sample={}
    for k in ARMS:
        delta=np.array([abs(a[k]-b[k]) for a,b in use])
        stats[k]=dict(mean=float(delta.mean()),median=float(np.median(delta)),
                      q95=float(np.quantile(delta,.95)),below=int((delta<.5).sum()))
        if k!='escala':
            sample[k]=(resampled_q(delta,w,.50),resampled_q(delta,w,.95),w@delta/w.sum(1))
    diff={}
    for a,c in [('old','main'),('testigo','pareado')]:
        diff[c]=dict(median=ci(sample[c][0]-sample[a][0]),q95=ci(sample[c][1]-sample[a][1]),
                     mean=ci(sample[c][2]-sample[a][2]))
    return dict(signal=group_stats(pos),control=group_stats(ctrl),estimates=stats,delta95=diff)


def late(primary,q95):
    groups=defaultdict(dict)
    for r in primary:
        if r['series']=='final31':
            groups[r['group']][r['variant']]=r
    weights=boot(list(groups),31341)
    result={}
    for name,lights in [('all',[0,1]),('plain',[0]),('light',[1])]:
        pairs=[]
        for group_id,f in enumerate(groups.values()):
            for light in lights:
                a,c=f['senal'+str(light)],f['senal'+str(light+4)]
                if a['main'] is not None and c['main'] is not None:
                    pairs.append((group_id,a,c))
        w=weights[:,[i for i,a,c in pairs]]
        x=np.array([c['T']-a['T'] for _,a,c in pairs])
        if np.any(x<=0):
            raise ValueError('Orden temporal incorrecto')
        stats=dict(total=len(groups)*len(lights),n=len(x),realMean=float(x.mean()))
        slopes={}
        for k in ARMS:
            y=np.array([c[k]-a[k] for _,a,c in pairs])
            slopes[k]=(w@(x*y))/(w@(x*x))
            stats[k]=dict(slope=float(x@y/(x@x)),slope95=ci(slopes[k]),
                          mean=float(y.mean()),correct=int((y>0).sum()),overNoise=int((y>q95).sum()))
        stats['delta95']=ci(slopes['main']-slopes['old'])
        stats['penaltyDelta95']=ci(slopes['pareado']-slopes['testigo'])
        result[name]=stats
    return result


def write_csv(path,rows):
    def line(r):
        v=dict(banco=r['series'],familia=r['group'][1]+1,id=r['key'],original=r.get('original'),
               variante=r['variant'],guante=int(r['cfg']['glove']),vecino=int(r['cfg']['neighbor']),
               control=int(r['control']),seguimiento=int(r['tracked']),T90_simulado_s=r['T'])
        for k,name in zip(ARMS,('30','testigo','pareado','escala','31'),strict=True):
            v['T90_'+name+'_s']=r[k]
            v['error_abs_'+name+'_s']=error(r,k)
        v['inferior31_s'],v['superior31_s']=r['interval'] or [None,None]
        v['sha256']=r['hash']
        return v
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(line(rows[0])))
        out.writeheader()
        out.writerows(map(line,rows))


def examine(b,d,out,manifest):
    verify_digest(b,Path(__file__).resolve().parents[1]/'Ritmo30/congelado30.sha256')
    verify_digest(d,manifest/'congelado31.sha256')
    primary=[]
    pairs=[]
    for s in EXAM:
        truth=readbank(b,d,s)
        primary.extend(r for r in truth.values() if 'original' not in r)
        pairs.extend((truth[r['original']],r) for r in truth.values() if 'original' in r)
        print('Leído',s,flush=True)
    pos=[r for r in primary if not r['control']]
    groups=dict(total=primary,slow=[r for r in pos if r['T']>=6.],short=[r for r in pos if r['T']<6.])
    if (len(primary),len(pairs),len(pos),len(groups['slow']))!=(3480,1160,2304,1144):
        raise ValueError('Examen incompleto')
    groups.update({s:[r for r in primary if r['series']==s] for s in EXAM})
    for a,c in [(0,3),(3,4),(4,5),(5,6),(6,8),(8,100)]:
        groups[f'{a}_{c}']=[r for r in pos if a<=r['T']<c]
    for feature in ('glove','neighbor'):
        for state in (True,False):
            groups[feature+str(state)]=[r for r in primary if r['cfg'][feature]==state]
    groups['both']=[r for r in primary if r['cfg']['glove'] and r['cfg']['neighbor']]
    comparisons={}
    for name,g in [('total',pos),('slow',groups['slow']),('short',groups['short'])]:
        comparisons[name]={'main':compare(g,'old','main'),'penalty':compare(g,'testigo','pareado')}
    summary={s:{k:describe(g,k) for k in ARMS} for s,g in groups.items()}
    intervals_by_group={s:dict(main=intervals(g),
                       old=intervals([dict(r,main=r['old'],interval=r['oldInterval']) for r in g]))
                       for s,g in groups.items() if s in ('total','slow','short')}
    noise=repetitions(pairs)
    report=dict(summary=summary,comparison=comparisons,repeat=noise,intervals=intervals_by_group,
                late=late(primary,noise['estimates']['old']['q95']))
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'Mediciones.csv',primary)
    write_csv(out/'Repeticiones.csv',[r for a,r in pairs])
    (out/'Resultados.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    return report


if __name__=='__main__':
    torch.set_num_threads(2)
    info=examine(*map(Path,sys.argv[1:4]),Path(sys.argv[4]) if len(sys.argv)>4 else Path(__file__).parent)
    for k,v in info['summary']['total'].items():
        print(k,v['hits'],v['read'],v['mae'],v['fp'])
