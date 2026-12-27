"""Prueba de transferencia con dos reflejos de idéntico ritmo de fondo."""
from pathlib import Path
import csv
import json
import sys
import numpy as np
from sklearn.metrics import roc_auc_score,brier_score_loss
from banco28 import PAIRS
from destellos28 import register,SETS
from evaluar26 import read,group_by_scene,avg
from evaluar28 import integrity,labeled,table,contrast

NAMES=['combined','adapted','context','transient','guardC','strictC','doubleC']


def load(h,s):
    rows=labeled(h,s)
    pred=read(h/s/'pred28C.jsonl',len(rows))
    for r in rows:
        p=pred[r['key']]
        if any(p[k]!=v for k,v in r['p'].items()) or ('transient' in p)!=('combined' in p):
            raise ValueError('Cambió la admisión o la referencia')
        if ('shared' in p)!=('sharedC' in p):
            raise ValueError('Cambió la cobertura del descriptor')
        r['p']=p
    return rows


def check(rows):
    for g in group_by_scene(rows):
        if set(g)!={*PAIRS,'AA_n','AB_n'}:
            raise ValueError('Variantes incorrectas')
        for tag,r in g.items():
            if r['lightA']!=r['lightB'] or r['control']!=tag.endswith('_n') or any(
                    r[k]!=g['AA'][k] for k in ('cfg','onset','truthXY','camera','lightA','lightShape','strength',
                                              'bumpA','bumpB','peak','width','delay','echo','skew','shifted','rho',
                                              'amount','source','tint','widths','position')):
                raise ValueError('Fuentes o tiempos incompatibles')


def coherence(groups):
    rows=[g[k] for g in groups for k in PAIRS if 'sharedC' in g[k]['p']]
    y=np.array([r['variant'] in ('AA','BB') for r in rows])
    result={}
    for name in ['shared','sharedC']:
        x=np.array([r['p'][name] for r in rows])
        diffs=[g[a]['p'][name]-g[b]['p'][name] for g in groups for a,b in [('AA','AB'),('BB','BA')]
               if name in g[a]['p'] and name in g[b]['p']]
        result[name]=dict(n=len(x),auc=round(float(roc_auc_score(y,x)),5),
                          brier=round(float(brier_score_loss(y,x)),5),synced=avg(x[y]),different=avg(x[~y]),
                          correct=int(sum((x>=.5)==y)),pairs=len(diffs),right=sum(v>0. for v in diffs))
    return result


def auc_differences(groups,weights):
    # Cada comparación recibe el producto de las multiplicidades de sus
    # escenas. Conservar también los pares que provienen de la misma escena.
    values=[]
    for name in ('shared','sharedC'):
        def collect(tags):
            return np.array([[g[t]['p'].get(name,np.nan) for t in tags] for g in groups])
        positive,negative=collect(['AA','BB']),collect(['AB','BA'])
        d=positive[:,None,:,None]-negative[None,:,None,:]
        wins=np.sum((d>0.)+.5*(d==0.),axis=(2,3))
        n=np.isfinite(positive).sum(1)
        m=np.isfinite(negative).sum(1)
        values.append(np.sum((weights@wins)*weights,axis=1)/((weights@n)*(weights@m)))
    return values[1]-values[0]


def export(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['escena','id','variante','camara','sensor_modificado','control','T90_s','base_s','pico_yema_s',
                    'pico_falange_s','coincidencia28','coincidencia28C','destello','pesoS_28B','pesoS_28C',
                    '27_s','28_s','28B_s','28C_s','veto_s','estricto_s','doble_s','sha256'])
        for r in rows:
            t=r['variant']
            w.writerow([r['group']+1,r['key'],t,r['camera'],int(r['shifted']),int(r['control']),
                        None if r['control'] else r['cfg']['t90'],r['lightA'],r['bump'+t[0]],r['bump'+t[1]],
                        *[r['p'].get(k) for k in ['shared','sharedC','flash','shaftWeight','shaftC']+NAMES],r['hash']])


def evaluate(h,z,out):
    register()
    integrity(h,z)
    s='repuntes'
    seed,n,m=SETS[s]
    check(read(h/'destellos/truth.jsonl',864).values())
    rows=load(h,s)
    check(rows)
    groups=group_by_scene(rows)
    weights=np.random.default_rng(seed+3).multinomial(n,np.full(n,1./n),10000)
    co=coherence(groups)
    d=auc_differences(groups,weights)
    if abs(auc_differences(groups,np.ones((1,n)))[0]-(co['sharedC']['auc']-co['shared']['auc']))>1.1e-5:
        raise ValueError('Error en el área ROC por escena')
    summary=dict(total=table(rows,NAMES),coherence=co,aucCI=np.quantile(d,[.025,.975]).round(5).tolist(),
                 change={k:contrast(groups,k,weights,'transient') for k in ['combined','adapted','context']},
                 shifted={},variant={k:table([g[k] for g in groups],NAMES) for k in groups[0]})
    for flag in (True,False):
        sub=[g for g in groups if g['AA']['shifted']==flag]
        summary['shifted'][str(flag)]=dict(coherence=coherence(sub),total=table([r for g in sub for r in g.values()],NAMES))
    export(out/'Destellos.csv',rows)
    (out/'Destellos.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print(co,summary['aucCI'],summary['change']['context'],flush=True)
    print([(k,p['read'],p['hits'],p['mae'],p['fp']) for k,p in summary['total'].items()],flush=True)


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))
