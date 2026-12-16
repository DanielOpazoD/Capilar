"""Segunda comparación con los mismos videos y los mismos rechazos por lector."""
from pathlib import Path
import csv
import sys
import json
import numpy as np
from evaluar26 import group_by_scene,read,avg,q,error
from evaluar28 import integrity,labeled,table,contrast,clocks,BINS
from contexto28 import bounds,TAGS,FILTERS
from replica28 import register,EXTRA,FRESH
from datos28 import TOTAL

NAMES=['combined','fixed','adapted','pOnly','sOnly',*TAGS,*FILTERS]


def load(h,s):
    labels=labeled(h,s)
    pred=read(h/s/'pred28B.jsonl',TOTAL[s])
    for r in labels:
        p=pred[r['key']]
        if any(p[k]!=v for k,v in r['p'].items()) or any(('combined' in p)!=(name in p) for name in TAGS):
            raise ValueError('Cambió el estimador de referencia')
        if 'combined' in p:
            weights=[p[k] for k in ('baseWeight','pulpWeight','shaftWeight')]
            if min(weights)<0. or abs(sum(weights)-1.)>1.e-7:
                raise ValueError('Pesos inválidos')
            if abs(np.dot(weights,[p['combined'],p['pOnly'],p['sOnly']])-p['context'])>1.e-6:
                raise ValueError('Tiempo incompatible')
        for one,two in zip(FILTERS,['guarded','strict','both'],strict=True):
            if (one in p)!=(two in p) or (one in p and p[one]!=p['context']):
                raise ValueError('Cambió un veto')
        r['p']=p
    return labels


def describe(rows,s,params):
    groups=group_by_scene(rows)
    seed,n,m=EXTRA[s]
    if len(groups)!=n or len(rows)!=n*m:
        raise ValueError('Tamaño incorrecto')
    weights=np.random.default_rng(seed+5).multinomial(n,np.full(n,1./n),10000)
    def total(part):
        return table(part,NAMES)
    def by(fn):
        return {str(k):total([r for r in rows if fn(r)==k]) for k in sorted({fn(r) for r in rows})}
    def lens(part):
        active=[r for r in part if not r['control'] and 'context' in r['p']]
        inside=0
        widths=[]
        for r in active:
            l,u=bounds(r['p'],params)
            inside+=int(l<=r['cfg']['t90']<=u)
            widths.append(u-l)
        return dict(n=len(active),inside=inside,width=q(widths),clipped=sum(r['p']['clipped'] for r in active),
                    averages={k:avg([r['p'][k] for r in active])
                              for k in ['focus','shared','baseWeight','shaftWeight','pulpWeight','weight']})
    report=dict(total=total(rows),camera=by(lambda r:r['camera']),variant=by(lambda r:r['variant']),
                glove=by(lambda r:r['cfg']['glove']),neighbor=by(lambda r:r['cfg']['neighbor']),
                intervals=lens(rows),duration={label:total([r for r in rows if not r['control']
                                             and a<=r['cfg']['t90']<b]) for label,a,b in BINS},
                change={k:contrast(groups,k,weights,'context') for k in ['half','combined','adapted',
                                                                        'fixed','pOnly','sOnly','onlyP','onlyS']})
    if s=='contraste28':
        report['coherence']=clocks(groups)
        report['shifted']=by(lambda r:r['shifted'])
        report['comparisons']={}
        for name,tags in [('compartida',('AA','BB')),('distinta',('AB','BA')),('solo_yema',('A0',)),('sin_foco',('00',))]:
            part=[r for r in rows if r['variant'] in tags]
            report['comparisons'][name]=dict(lens(part),total=total(part))
        report['equalT90']=total([r for r in rows if r['gloss']==r['cfg']['t90']])
    return report


def export(path,rows,params):
    fields=['timeTip','timeShaft','shared','focus','clipped','baseWeight','pulpWeight','shaftWeight']
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['escena','id','variante','camara','sensor_modificado','guante','vecino','control','T90_s',
                    'luz_yema_s','luz_falange_s','estimacion_luz_yema_s','estimacion_luz_falange_s',
                    'coincidencia','foco','recorte','peso27','pesoP','pesoS','27_s','mezcla_fija_s','28_s',
                    'P_s','S_s','28B_s','mitad_s','foco_P_s','foco_S_s','veto_s','estricto_s','doble_s',
                    'inferior28B_s','superior28B_s','sha256'])
        for r in rows:
            p,c=r['p'],r['cfg']
            tag=r['variant']
            light=r.get('light'+tag[1]) if 'lightA' in r else None
            w.writerow([r['group']+1,r['key'],tag,r['camera'],int(r.get('shifted',False)),int(c['glove']),
                        int(c['neighbor']),int(r['control']),None if r['control'] else c['t90'],
                        r['gloss'] if 'lightA' in r else None,light,*[p.get(k) for k in fields+NAMES],
                        *bounds(p,params),r['hash']])


def evaluate(h,z,out):
    register()
    integrity(h,z)
    params=json.loads((h/'modeloB.json').read_text())
    stats={}
    for s,label in zip(FRESH,['Contraste','Habitual'],strict=True):
        rows=load(h,s)
        stats[s]=describe(rows,s,params)
        export(out/(label+'.csv'),rows,params)
        print(s,[(k,p['read'],p['hits'],p['mae'],p['fp']) for k,p in stats[s]['total'].items()],flush=True)
        print(stats[s]['change']['half'],stats[s]['intervals'],flush=True)
    (out/'Confirmacion.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))
