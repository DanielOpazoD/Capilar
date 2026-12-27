"""Examen por familias, respetando controles, abstenciones y repeticiones."""
from collections import Counter
import csv
import json
import numpy as np
from decidir35 import load,predict,CLOCKS
from laboratorio35 import gather,pairs,join,report,quantile,save,finite
from campos35 import ROOT,TEST
from evaluar34 import change
from evaluar33 import weights,bounds,GROUPS
from evaluar31 import resampled_q

METHODS=(*CLOCKS,'comun','final')


def apply(rows,policy):
    use=[r for r in rows if 'obs' in r]
    q=join(use)
    out=predict(q,policy)
    for i,r in enumerate(use):
        r['onset']=float(q['onset'][i])
        r['proof']=float(out['proof'][i])
        if q['admit'][i]:
            r.update({k:float(v) for k,v in zip(CLOCKS,out['y'][i],strict=True)})
            r['comun']=float(out['value'][i])
            if out['admit'][i]:
                r['final']=r['comun']
                r['radius']=float(out['radius'][i])
            else:
                r['veto']='sin seguimiento hasta el cruce' if not out['support'][i] else 'luz sin respaldo'
        elif out['admit'][i]:
            raise AssertionError('Admisión agregada')
    return rows


def pair_report(rows,kind):
    raw=pairs(rows,kind)
    resp={}
    compare=kind not in ('ruido','reflejo')
    for key in ('base','final'):
        use=[(r,v) for r,v in raw if key in r and key in v]
        part=dict(n=len(raw),both=len(use),flips=sum((key in r)!=(key in v) for r,v in raw))
        resp[key]=part
        if not use:
            continue
        t=np.array([b['T']-a['T'] for a,b in use])
        if not np.all(t>0 if compare else t==0):
            raise ValueError('Par inválido')
        w,ix=weights([a for a,b in use])
        w=w[:,ix]
        dists={}
        for name in (*CLOCKS,'comun') if key=='base' else ('base','stable','final'):
            y=np.array([b[name]-a[name] for a,b in use])
            if compare:
                vals=(w@(t*y))/(w@(t*t))
                part[name]=dict(true=float(t.mean()),estimated=float(y.mean()),order=int(sum(y>0.)),
                                slope=float(t@y/(t@t)),slope95=bounds(vals),pairMAE=float(abs(y-t).mean()))
            else:
                vals=resampled_q(abs(y),w,.95)
                part[name]=dict(mean=float(abs(y).mean()),median=quantile(abs(y),.5),
                                p95=quantile(abs(y)),p95CI=bounds(vals),over=int(sum(abs(y)>=.50)))
            dists[name]=vals
        k='comun' if key=='base' else 'final'
        part['deltaVsStable95']=bounds(dists[k]-dists['stable'])
        if key=='base':
            part['tissueVsColor95']=bounds(dists['tejido']-dists['color'])
    return resp


def alarms(rows):
    def keys(k):
        return {r['key'] for r in rows if r['T']==0. and k in r}
    prior=keys('base')
    new=keys('final')
    cs={r['group'] for r in rows if not r['T']}
    fired={r['group'] for r in rows if not r['T'] and 'final' in r}
    return dict(previous=sorted(prior),found=sorted(new),added=sorted(new-prior),
                blocked=sorted(prior-new),families=len(cs),withAlarm=len(fired),
                zeroUpper95=1-.05**(1./len(cs)) if not fired and cs else None)


def data(rows):
    primary=[r for r in rows if not r['rep']]
    pos=[r for r in primary if r['T']]
    ctrl=[r for r in primary if not r['T']]
    late=[r for r in pos if r['T']>=6.]
    def stats(v):
        return {k:report(v,k) for k in METHODS}
    summary=dict(files=len(rows),families=len({(r['bank'],r['group']) for r in rows}),
                 overall=stats(primary),slow=stats(late),alarms=alarms(primary))
    if summary['alarms']['added']:
        raise ValueError('Se añadió una falsa alarma')
    groups={k:[r for r in pos if a<=r['T']<b] for k,(a,b) in GROUPS.items()}
    groups.update(glove=[r for r in pos if r['glove']],bare=[r for r in pos if not r['glove']],
                  three=[r for r in pos if r['n']==3],two=[r for r in pos if r['n']==2],
                  neighbor=[r for r in pos if r['neighbor']],orbit=[r for r in pos if r['orbit']],
                  high=[r for r in pos if r['width']>=200])
    summary['groups']={k:stats(v) for k,v in groups.items()}
    summary['controls']={k:stats([r for r in ctrl if r['kind']==k]) for k in sorted({r['kind'] for r in ctrl})}
    summary['status']=dict(Counter(r.get('veto') or r['reason'] or ('medido' if 'final' in r else 'sin señal 34') for r in pos))
    summary['changes']={k:{a+'-'+b:change(v,a,b) for a,b in
         [('base','final'),('stable','final'),('stable','comun'),('color','tejido'),('tejido','ritmo')]}
         for k,v in [('all',pos),('slow',late)]}
    summary['pairs']={k:pair_report(rows,k) for k in ('adyacentes','extremos','independiente','reflejo','ruido')}
    measured=[r for r in pos if 'final' in r]
    summary['timing']=dict(start=finite([abs(r['onset']-r['start']) for r in measured]),
        end=finite([abs(r['onset']+r['final']-r['start']-r['T']) for r in measured]),
        n=len(measured),within=sum(abs(r['final']-r['T'])<=r['radius'] for r in measured),
        medianRadius=quantile([r['radius'] for r in measured],.50))
    return summary


def export(rows,file):
    cols=['bank','key','group','kind','T','rep','glove','n','neighbor','orbit','sweep','width','start',
          'onset','reason','veto',*METHODS,'radius','proof','digest']
    with file.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,cols,extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def run():
    rows=apply(sum((gather(name) for name in TEST),[]),load())
    s=data(rows)
    export(rows,ROOT/'examen.csv')
    save(ROOT/'examen.json',s)
    for k,v in s['overall'].items():
        print(k,v['read'],v['hits'],round(v['mae'],4),v['fp'],s['slow'][k]['hits'],flush=True)
    for k,v in s['pairs'].items():
        print(k,v['final']['both'],v['final']['final'],flush=True)


if __name__=='__main__':
    run()
