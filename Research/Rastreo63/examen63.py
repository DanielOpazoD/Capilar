"""Comparación por mano completa, sin excluir los casos en que el lector se abstiene."""
from collections import Counter
import csv,json,sys,time
import numpy as np
from inferir63 import HERE,ROOT,OUT,old,save,digest,estimate,cached,cache,baseline,summary
from ajustar63 import predictions,verify,STAGES,signature
from decision63 import evidence,apply63,eligible
from evaluar61 import score,joint
from geometria63 import stats,geometry,concatenate,improvement_by_hand
from banco63 import SETS,TEST
from contacto63 import overlap,breakdown,targeted

def get(name,p):
    rows,z,oldraw,prior,q,raw=predictions(name)
    if name=='frontera':
        assert {r['seed'] for r in rows}==set(range(1908001,1908201))
        assert all(digest(ROOT/'control/limites/clips'/(r['key']+'.mp4'))==r['sha'] for r in rows)
        ids=set(z['index'][eligible(q,p)].tolist())
        return dict(total=len(rows),anchored=len(z['index']),false=len(ids),
              kinds=dict(Counter(r['kind'] for r in rows)),breakdown=dict(Counter(rows[i]['kind'] for i in ids)))
    first,n=SETS.get(name,(1907001,64))
    assert len(rows)==n*(7 if name=='pares' else 3 if name=='coincide' else 12) and {r['seed'] for r in rows}==set(range(first,first+n))
    out=apply63(rows,z,prior,q,p)
    geo=geometry(z,raw[1],oldraw)
    index={int(i):j for j,i in enumerate(z['index'])}
    records=[];audit=[]
    for i,(r,e,v) in enumerate(zip(rows,prior,out,strict=True)):
        item=dict(r,base=e,group=name)
        records.append((item,v))
        result=score(item,v)
        added=e is None and v is not None
        if added:assert old.allow(r['why'])
        detail=dict(banco=name,mano=r['seed'],clip=r['key'],sha256=r['sha'],clase=r['kind'],variante=r.get('view',''),
          guante=int(r['glove']),giro=int(r['dynamic']),brillo=int(r['spec']),fps=r['fps'],crf=r['crf'],objetivo=r['T'],
          retiradaReal=r['start'],retiradaDetectada=r.get('onset'),ancla=r['reason'],previo=r['why'],
          t62=e and e['t90'],t63=v and v['t90'],nueva=int(added),falso=int(result['fp']),
          anticipado=int(result['early']),acierto=int(result['hit']),error=result['error'])
        if i not in index:
            why='lectura de 62' if e else r['reason']
        else:
            j=index[i]
            for k in ('confidence','event','first','tail','spread','confirm','clear','stable','lost','anyLight'):
                detail[k]=float(q[k][j])
            if q['confirm'][j]>=99.:detail.update(confirm=None,stable=None)
            t=q['estimate'][j]
            if e:why='lectura de 62'
            elif not old.allow(r['why']):why='exclusión previa'
            elif not q['coverage'][j]:why='color oculto'
            elif t<.8 or t>p['horizon']:why='fuera del rango de rescate'
            elif q['first'][j]<=.23 or q['event'][j]<.85 or q['tail'][j]>.025:why='recuperación incierta'
            elif q['confidence'][j]<p['score'] or q['spread'][j]>p['agreement']:why='tiempo incierto'
            elif not added:why='reposo sin corroborar'
            else:why='rescate de 63'
        detail.update(decision=why)
        audit.append(detail)
    return dict(records=records,audit=audit,geo=geo,seeds=np.array([rows[i]['seed'] for i in z['index']]),
                rows=rows,z=z,q=q,prior=prior,out=out,oldraw=oldraw,raw=raw)

def reduce(pairs):
    rows,out=zip(*pairs)
    return joint(rows,out)

def intervals(pairs):
    ids=sorted({r['seed'] for r,_ in pairs})
    def one(t):
        rs=[(r,e) for r,e in pairs if r['seed']==t and r['T'] is not None]
        a=[score(r,r['base']) for r,e in rs]
        b=[score(r,e) for r,e in rs]
        return [len(rs),sum(x['valid'] for x in a),sum(x['valid'] for x in b),
             sum(x['hit'] for x in a),sum(x['hit'] for x in b),sum(x['error'] or 0. for x in a),sum(x['error'] or 0. for x in b)]
    groups=np.array([one(k) for k in ids])
    v=np.random.default_rng(63807).integers(0,len(ids),size=(6000,len(ids)))
    n,a,b,x,y,u,w=groups[v].sum(1).T
    def rng(m):return np.quantile(m,[.025,.975]).tolist() if m.size else None
    ok=(a>0)&(b>0)
    return dict(hands=len(ids),handsAdded=int(np.sum(groups[:,2]>groups[:,1])),coverage=rng((b-a)/n),
                yieldHits=rng((y-x)/n),precision=rng((y[ok]/b[ok])-(x[ok]/a[ok])),
                mae=rng((w[ok]/b[ok])-(u[ok]/a[ok])),drawsWithBoth=int(ok.sum()))

def report(collection):
    pairs=sum([v['records'] for v in collection],[])
    audit=sum([v['audit'] for v in collection],[])
    slow=[x for x in pairs if (x[0]['T'] or -1)>=6.]
    total=reduce(pairs)
    geo=concatenate([v['geo'] for v in collection])
    seeds=np.concatenate([v['seeds'] for v in collection])
    out=dict(all=total,slow=reduce(slow),quick=reduce([x for x in pairs if 0<(x[0]['T'] or -1)<3.]),
       mid=reduce([x for x in pairs if 3.<=(x[0]['T'] or -1)<6.]),uncertainty=intervals(pairs),geometry=stats(geo),
       flowGain=improvement_by_hand(geo,seeds),why=dict(Counter(a['decision'] for a in audit if a['objetivo'] is not None)),
       anchors=sum(a['ancla']=='ok' for a in audit))
    out['subgroups']={}
    for field in ('glove','dynamic','kind'):
        for value in sorted({r[field] for r,e in pairs}):
            out['subgroups'][field+'_'+str(value)]=reduce([(r,e) for r,e in pairs if r[field]==value])
    return out

def ablations(data,p):
    # Se desactiva cada mecanismo solo en la etapa de nueve redes. El control externo de visibilidad queda fijo.
    results={}
    for label in ('normal','fijo','sinMascara'):
        errors=[];pairs=[]
        for v in data:
            rows,z,raw=v['rows'],v['z'],v['raw']
            branch=raw[1] if label=='normal' else dict(raw[1],**cached(v['audit'][0]['banco'],label))
            _,a,b=baseline(rows,z,v['oldraw'])
            q=evidence(z,a,b,[raw[0],branch,raw[2]])
            out=apply63(rows,z,v['prior'],q,p)
            pairs.extend([(r,e) for (r,_),e in zip(v['records'],out)])
            yes=z['y']>0
            errors.extend(abs(z['y'][yes]-estimate(branch)['estimate'][yes]).tolist())
        results[label]=dict(n=len(errors),mae=float(np.mean(errors)),hit=float(np.mean(np.array(errors)<.5)),emissions=reduce(pairs))
    return results

def twins(v):
    raw=v['raw'];r=v['rows'];z=v['z'];q=v['q']
    ids={(r[i]['seed'],r[i]['view']):j for j,i in enumerate(z['index'])}
    out={}
    for view in dict.fromkeys(item['view'] for item in r):
        paired=[(j,ids[s,view]) for (s,k),j in ids.items() if k=='original' and (s,view) in ids]
        if not paired:continue
        x,y=np.array(paired).T
        t=abs(q['estimate'][x]-q['estimate'][y])
        a=raw[1]['flow']
        diff=np.linalg.norm((a[x]-a[y])-(z['flow'][x,...,:2]-z['flow'][y,...,:2]),axis=-1)
        visible=(z['flow'][x,...,2]>.5)&(z['flow'][y,...,2]>.5)
        both=sum(v['out'][z['index'][i]] is not None and v['out'][z['index'][j]] is not None for i,j in paired)
        out[view]=dict(n=len(t),rawMedian=float(np.median(t)) if view!='sin señal' else None,
           rawWithin=int((t<.25).sum()) if view!='sin señal' else None,both=both,blackouts=int(q['lost'][y].sum()),
           relativeFlow=float(np.mean(diff[visible])),comparison=reduce([pair for pair in v['records'] if pair[0]['view']==view]))
    return out

def csv_file(dest,items):
    labels=list(dict.fromkeys(k for item in items for k in item))
    with dest.open('w',encoding='utf-8-sig',newline='') as h:
        w=csv.DictWriter(h,fieldnames=labels)
        w.writeheader();w.writerows(items)

def main():
    p=verify()
    info={}
    for n in TEST:
        v=get(n,p)
        overlap(v)
        info[n]=v
        print(n,reduce(v['records']),flush=True)
    modes={'intenso':[info['brillo'],info['giro']],'total':list(info.values())}
    groups={k:report([v]) for k,v in info.items()}
    groups.update({k:report(v) for k,v in modes.items()})
    extra=get('frontera',p)
    paired=get('pares',p)
    ablate=ablations(modes['intenso'],p)
    direct=targeted(p,get,reduce,csv_file,OUT)
    result=dict(overlap=breakdown(modes['intenso']),direct=direct,groups=groups,negativeTest=extra,twins=twins(paired),ablations=ablate,lock=signature())
    def passes(v):
        t=v['all']
        a,b=t['base'],t['candidate']
        return (t['newfp']==0 and b['valid']>a['valid'] and b['hit']>a['hit'] and
           (a['precision'] is None or b['precision']>=a['precision']) and (a['mae'] is None or b['mae']<=a['mae']))
    result['passes']=all(passes(groups[k]) for k in modes) and not extra['false'] and not direct['total']['newfp'] and not reduce(paired['records'])['newfp']
    audit=sum([v['audit'] for v in info.values()],[])
    assert len(audit)==2304 and len(set(x['sha256'] for x in audit))==len(audit)
    csv_file(OUT/'Decisiones.csv',audit)
    csv_file(OUT/'Contrastes.csv',paired['audit'])
    save(HERE/'Resultados.json',result)
    print('Controles',extra,'Apto para comparación en el laboratorio',result['passes'])

if __name__=='__main__':main()
