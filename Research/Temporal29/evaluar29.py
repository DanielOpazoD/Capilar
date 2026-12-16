"""Comparación confirmatoria emparejada y prueba del reloj del contexto."""
from pathlib import Path
import csv
import json
import sys
import numpy as np
from banco29 import SETS
from inverso29 import register,SPLIT
from integridad29 import ALL,cases,validate
from calibrar29 import interval,REPORT
from evaluar26 import avg,q,performance,group_by_scene

BANDS={'0–3':(0.,3.),'3–4':(3.,4.),'4–5':(4.,5.),'5–6':(5.,6.),
       '6–7,55':(6.,7.55),'7,55+':(7.55,np.inf),'6+':(6.,np.inf),'0–6':(0.,6.)}
KEYS=('combined','clean','simple','time29','veto29','strict29','both29')


def selected(r,band=None):
    if r['control']:
        return False
    if band is None:
        return True
    lo,hi=BANDS[band]
    return lo<=r['cfg']['t90']<hi


def table(rows,methods=KEYS):
    result={}
    for k in methods:
        e=[r['p'][k]-r['cfg']['t90'] for r in rows if not r['control'] and k in r['p']]
        result[k]=dict(performance(rows,k),bias=avg(e),bad=sum(abs(v)>1.5 for v in e),
                       early=sum(v<=-.5 for v in e),late=sum(v>=.5 for v in e))
    return result


def bootstrap(groups,series=ALL):
    # Dentro de cada banco se muestrean familias enteras. Las variantes de
    # una escena y las lecturas de los dos algoritmos nunca se separan.
    w=np.zeros((10000,len(groups)),dtype=np.int16)
    for s in series:
        idx=[j for j,g in enumerate(groups) if next(iter(g.values()))['series']==s]
        if idx:
            rng=np.random.default_rng(SETS[s][0]+23)
            w[:,idx]=rng.multinomial(len(idx),np.full(len(idx),1./len(idx)),len(w))
    return w


def ci(v):
    z=v[np.isfinite(v)]
    return np.quantile(z,[.025,.975]).round(5).tolist() if len(z) else None


def compare(groups,w,band,method):
    matrix=[]
    for g in groups:
        a=[r for r in g.values() if selected(r,band)]
        keep=[r for r in a if 'time29' in r['p']]
        ya=[abs(r['p']['time29']-r['cfg']['t90']) for r in keep]
        yb=[abs(r['p'][method]-r['cfg']['t90']) for r in keep]
        gain=sum(x<.5<=y for x,y in zip(ya,yb,strict=True))
        loss=sum(y<.5<=x for x,y in zip(ya,yb,strict=True))
        matrix.append([gain,loss,len(a),sum(ya)-sum(yb),len(keep)])
    total=np.sum(matrix,axis=0)
    if not total[2] or not total[4]:
        return None
    v=w@np.array(matrix)
    with np.errstate(invalid='ignore',divide='ignore'):
        return dict(gain=int(total[0]),loss=int(total[1]),hitsPP=round(float(100*(total[0]-total[1])/total[2]),5),
                    hitsCI=ci(100*(v[:,0]-v[:,1])/v[:,2]),mae=round(float(total[3]/total[4]),5),
                    maeCI=ci(v[:,3]/v[:,4]))


def response(groups,w,pairs):
    # Una pendiente de 1 transmite íntegramente la diferencia de tiempo.
    out={}
    for method in ('combined','clean','time29'):
        matrix=[]
        for g in groups:
            available=[(g[a],g[b]) for a,b in pairs if method in g[a]['p'] and method in g[b]['p']]
            num=den=change=error=0.
            for a,b in available:
                true=b['cfg']['t90']-a['cfg']['t90']
                delta=b['p'][method]-a['p'][method]
                num+=delta*true
                den+=true*true
                change+=abs(delta)
                error+=abs(delta-true)
            matrix.append([num,den,change,error,len(available)])
        total=np.sum(matrix,axis=0)
        samples=w@np.asarray(matrix)
        result=dict(pairs=int(total[4]),possible=len(groups)*len(pairs))
        if total[4]:
            with np.errstate(invalid='ignore',divide='ignore'):
                result.update(change=round(float(total[2]/total[4]),5),mae=round(float(total[3]/total[4]),5),
                              maeCI=ci(samples[:,3]/samples[:,4]))
                if total[1]:
                    result.update(slope=round(float(total[0]/total[1]),5),slopeCI=ci(samples[:,0]/samples[:,1]))
        out[method]=result
    return out


def uncertainty(groups,params):
    widths=[]
    inside=[]
    families=[]
    for g in groups:
        covered=[]
        for r in g.values():
            p=r['p']
            if not selected(r) or 'time29' not in p:
                continue
            t=r['cfg']['t90']
            lo,hi=interval(p,params)
            widths.append(hi-lo)
            inside.append(lo<=t<=hi)
            lo,hi=interval(p,params,'family')
            covered.append(lo<=t<=hi)
        if covered:
            families.append(all(covered))
    return dict(n=len(widths),inside=sum(inside),medianWidth=q(widths),groups=len(families),allInside=sum(families))


def summarize(rows,s,params,series=ALL):
    groups=group_by_scene(rows)
    w=bootstrap(groups,series)
    def delta(band):
        return {k:compare(groups,w,band,k) for k in ('combined','clean','simple')}
    results=dict(total=table(rows,REPORT),uncertainty=uncertainty(groups,params),change=delta(None),
                 bands={k:table([r for r in rows if selected(r,k)]) for k in BANDS},
                 contrast={k:delta(k) for k in ('6–7,55','7,55+','6+','0–6')})
    for key in ('glove','neighbor'):
        results[key]={str(flag):table([r for r in rows if r['cfg'][key]==flag]) for flag in (False,True)}
    results['camera']={c:table([r for r in rows if r['camera']==c]) for c in sorted({r['camera'] for r in rows})}
    if s in ('lentos','camaras29',SPLIT):
        inverse=s==SPLIT
        tags=('pausado','rapido') if inverse else ('base','luz')
        index=1 if inverse else 2
        results['slowSlope']=response(groups,w,[(a+str(index),a+str(index+1)) for a in tags])
        results['allSlope']=response(groups,w,[(a+'0',a+str(index+1)) for a in tags])
        results['invariance']=response(groups,w,[(tags[0]+str(i),tags[1]+str(i)) for i in range(index+2)])
        results['lamp']={k:table([r for r in rows if r['law']==k]) for k in sorted({r['law'] for r in rows})}
    return results


def export(path,rows,params):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['banco','escena','id','variante','camara','guante','vecino','foco','velocidad_entorno',
                    'control','t90_referencia_s','27_s','28D_s','recalibracion_s','base_s','pares_s','color_s',
                    'yema_s','masa_s','distribucion_RGB_s','doble_s','bosque_s','cola_s','promedio_s','29_s','filtro_s',
                    'estricto_s','doble_filtro_s','inferior_s','superior_s','error28D_s','error29_s','sha256'])
        for r in rows:
            p,c=r['p'],r['cfg']
            t=None if r['control'] else c['t90']
            def err(k):
                return None if t is None or k not in p else abs(p[k]-t)
            w.writerow([r['series'],r['group'][1]+1,r['key'],r['variant'],r['camera'],int(c['glove']),
                        int(c['neighbor']),r.get('law') if r.get('lit') else None,r.get('tempo'),int(r['control']),t,
                        *[p.get(k) for k in REPORT],*interval(p,params),err('clean'),err('time29'),r['hash']])


def evaluate(g,h,out):
    register()
    integrity=validate(g,h)
    params=json.loads((g/'modelo29.json').read_text())
    pooled=[]
    report={'integrity':integrity}
    for s in ALL:
        rows=cases(g,s)
        pooled.extend(rows)
        report[s]=summarize(rows,s,params)
        print(s,[(k,v['read'],v['hits'],v['mae'],v['fp']) for k,v in report[s]['total'].items()
                 if k in KEYS],flush=True)
    report['total']=summarize(pooled,'total',params)
    export(out/'Mediciones.csv',pooled,params)
    (out/'Resultados.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print('Principal',report['lentos']['contrast']['6–7,55'],flush=True)


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))
