"""Evaluación por escena de la transferencia de luz y del T90."""
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys

import numpy as np
from sklearn.metrics import roc_auc_score,brier_score_loss
from banco28 import TEST,SETS,PAIRS
from evaluar26 import read,group_by_scene,performance,avg,q,error
from selector28 import bounds
from confirmar26 import BINS
from adaptar28 import TAGS

EXTRA=('27B','guarded','strict','both')
METHODS=(*TAGS,*EXTRA)


def integrity(h,z):
    seeds=set()
    noise=set()
    for root in (z.parent/'r26',z):
        for p in root.glob('*/truth.jsonl'):
            for line in p.open():
                r=json.loads(line)
                seeds.add(r['cfg']['seed'])
                if 'noiseSeed' in r:
                    noise.add(r['noiseSeed'])
    for split,(_,n,m) in SETS.items():
        folder=h/split
        rows=read(folder/'truth.jsonl',n*m)
        a={r['cfg']['seed'] for r in rows.values()}
        b={r['noiseSeed'] for r in rows.values()}
        if len(a)!=n or len(b)!=n*m or a&seeds or b&noise:
            raise ValueError('Se repiten escenas o sorteos en '+split)
        seeds.update(a)
        noise.update(b)
        groups=group_by_scene(rows.values())
        if len(groups)!=n or any(len(g)!=m for g in groups):
            raise ValueError('Familias incompletas')
        for r in rows.values():
            if sha256((folder/'clips'/(r['key']+'.mp4')).read_bytes()).hexdigest()!=r['hash']:
                raise ValueError('Video cambiado')
        if split in ('aprende','ajuste','ciego','cambio','recalibrar','contraste28'):
            for g in groups:
                for tag in PAIRS:
                    if any(g[tag][k]!=g['AA'][k] for k in ('cfg','camera','truthXY','onset','lightA','lightB',
                                        'lightShape','tint','amount','widths','position','rho','source','strength')):
                        raise ValueError('Más de una intervención en la pareja')
                if split in TEST or split=='contraste28':
                    for tag in ('AA','AB'):
                        positive,negative=g[tag],g[tag+'_n']
                        if positive['control'] or not negative['control'] or any(
                            positive[k]!=negative[k] for k in ('cfg','camera','onset','lightA','lightB','truthXY','tint')):
                            raise ValueError('Control distinto')


def labeled(h,s):
    _,n,m=SETS[s]
    rows=read(h/s/'truth.jsonl',n*m)
    pred=read(h/s/'pred28.jsonl',n*m)
    before=read(h/s/'pred27.jsonl',n*m)
    for k,r in rows.items():
        p=pred[k]
        if r['hash']!=p['hash'] or before[k]['hash']!=p['hash'] or p.get('combined')!=before[k].get('combined'):
            raise ValueError('Video no emparejado')
        if any(('combined' in p)!=(name in p) for name in TAGS):
            raise ValueError('Admisión modificada')
        if any(name in p and 'combined' not in p for name in EXTRA):
            raise ValueError('Lectura nueva sin justificación')
        if 'adapted' in p and not 0.<=p['weight']<=1.:
            raise ValueError('Peso fuera del intervalo')
        r['p']=p
    return list(rows.values())


def contrast(groups,k,weights,method='adapted'):
    matrix=[]
    for g in groups:
        sig=[r for r in g.values() if not r['control']]
        selected=[r for r in sig if method in r['p']]
        delta=[error(r,method)-error(r,k) for r in selected]
        gain=sum(error(r,method)<.5<=error(r,k) for r in selected)
        loss=sum(error(r,k)<.5<=error(r,method) for r in selected)
        matrix.append([sum(delta),len(delta),gain,loss,len(sig)])
    values=weights@np.array(matrix)
    totals=np.sum(matrix,axis=0)
    def ci(x):
        return np.quantile(x,[.025,.975]).round(5).tolist()
    return dict(delta=round(float(totals[0]/totals[1]),5),
                maeCI=ci(values[:,0]/values[:,1]),
                hitsCI=ci((values[:,2]-values[:,3])*100/values[:,4]),
                gain=int(totals[2]),loss=int(totals[3]))


def clocks(groups):
    rows=[g[k] for g in groups for k in PAIRS if 'shared' in g[k]['p']]
    y=np.array([r['variant'][0]==r['variant'][1] for r in rows])
    out={}
    for name in ('clock','shared','weight'):
        idx=np.array([name in r['p'] for r in rows])
        a=np.array([r['p'][name] for r in rows if name in r['p']])
        result=dict(n=len(a),auc=round(float(roc_auc_score(y[idx],a)),5),
                    synced=avg(a[y[idx]]),different=avg(a[~y[idx]]))
        if name!='weight':
            result.update(brier=round(float(brier_score_loss(y[idx],a)),5),correct=int(sum((a>=.5)==y[idx])))
        diffs=[g[a]['p'][name]-g[b]['p'][name] for g in groups for a,b in [('AA','AB'),('BB','BA')]
               if name in g[a]['p'] and name in g[b]['p']]
        result.update(pairs=len(diffs),right=sum(d>0 for d in diffs),difference=avg(diffs))
        out[name]=result
    out['errorLights']=[avg([abs(r['p'][k]-r['light'+r['variant'][i]]) for r in rows])
                        for i,k in enumerate(['timeTip','timeShaft'])]
    return out


def table(rows,names=METHODS):
    return {k:dict(performance(rows,k),bad=sum(error(r,k)>1.5 for r in rows
                   if not r['control'] and k in r['p'])) for k in names}


def describe(rows,s,params):
    groups=group_by_scene(rows)
    seed,n,_=SETS[s]
    weights=np.random.default_rng(seed+5).multinomial(n,np.full(n,1/n),10000)
    sig=[r for r in rows if not r['control']]
    active=[r for r in sig if 'adapted' in r['p']]
    def by(fn):
        return {str(k):table([r for r in rows if fn(r)==k]) for k in sorted({fn(r) for r in rows})}
    inside=0
    widths=[]
    for r in active:
        l,u=bounds(r['p'],params)
        inside+=int(l<=r['cfg']['t90']<=u)
        widths.append(u-l)
    report=dict(total=table(rows),variant=by(lambda r:r['variant']),camera=by(lambda r:r['camera']),
                glove=by(lambda r:r['cfg']['glove']),neighbor=by(lambda r:r['cfg']['neighbor']),
                intervals=dict(n=len(active),inside=inside,width=q(widths)),
                duration={label:table([r for r in sig if a<=r['cfg']['t90']<b]) for label,a,b in BINS},
                change={k:contrast(groups,k,weights) for k in ['combined','fixed','pOnly','sOnly','clockOnly','utilityOnly']},
                percentiles={k:[q([r['p'][k] for r in active],level) for level in [.10,.50,.90]]
                             for k in ['weight','shared','disagreement']})
    if s!='general':
        report['coherence']=clocks(groups)
        report['equalT90']=table([r for r in rows if r['variant'] in PAIRS and r['gloss']==r['cfg']['t90']])
        report['byClock']={k:table([r for r in rows if r['variant'] in tags])
                           for k,tags in [('sync',['AA','BB']),('other',['AB','BA'])]}
        report['lightGap']={k:clocks([g for g in groups if a<=abs(g['AA']['lightA']-g['AA']['lightB'])<b])
                            for k,a,b in [('near',0.,1.5),('middle',1.5,3.),('far',3.,10.)]}
    return report


def export(path,rows,params):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['escena','id','variante','camara','guante','vecino','control','T90_s','luz_yema_s',
                    'luz_falange_s','luz_estimada_yema_s','luz_estimada_falange_s','coincidencia','peso_falange',
                    'solo_yema_s','con_falange_s','mezcla_fija_s','27_s','28_s','inferior28_s','superior28_s',
                    '27B_s','veto28_s','estricto_s','ambos_s','sha256'])
        for r in rows:
            p,c=r['p'],r['cfg']
            ref=None
            if 'lightA' in r and r['variant'][1]!='0':
                ref=r['light'+r['variant'][1]]
            w.writerow([r['group']+1,r['key'],r['variant'],r['camera'],int(c['glove']),int(c['neighbor']),
                       int(r['control']),None if r['control'] else c['t90'],r['gloss'],ref,
                       *[p.get(k) for k in ['timeTip','timeShaft','shared','weight','pOnly','sOnly','fixed','combined','adapted']],
                       *bounds(p,params),*[p.get(k) for k in EXTRA],r['hash']])


def evaluate(h,z,out):
    integrity(h,z)
    params=json.loads((h/'modelo.json').read_text())
    stats={}
    for s in TEST:
        rows=labeled(h,s)
        stats[s]=describe(rows,s,params)
        export(out/(s.capitalize()+'.csv'),rows,params)
        print(s,[(k,p['read'],p['hits'],p['mae'],p['fp']) for k,p in stats[s]['total'].items()],flush=True)
    (out/'Resultados.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))
