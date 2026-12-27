"""Estimaciones sobre los siete exámenes. Comparación retrospectiva, sin reajuste."""
import csv
from pathlib import Path
import json
import sys
import numpy as np
from replicar_final28 import EXAMS
from recuperacion28 import register
from datos28 import TOTAL
from evaluar26 import read,group_by_scene
from evaluar28 import labeled,contrast,table,BINS

METHODS=('combined','fixed','adapted','context','transient','always','clean','guardD','strictD','doubleD')


def cases(h,s):
    rows=labeled(h,s)
    pred=read(h/s/'pred28D.jsonl',TOTAL[s])
    for r in rows:
        p=pred[r['key']]
        if any(p[k]!=v for k,v in r['p'].items()):
            raise ValueError('Datos originales diferentes')
        for key in METHODS[:7]:
            if (key in p)!=('combined' in p):
                raise ValueError('Cambió la admisión')
        for key,prior in zip(METHODS[-3:],('guarded','strict','both'),strict=True):
            if (key in p)!=(prior in p) or (key in p and p[key]!=p['clean']):
                raise ValueError('Hay cambios en un veto')
        r.update(bank=s,p=p)
    return rows


def evaluate(h,out):
    register()
    sections={}
    pooled=[]
    matrices=[]
    for i,s in enumerate(EXAMS):
        rows=cases(h,s)
        groups=group_by_scene(rows)
        w=np.random.default_rng(28731+i).multinomial(len(groups),np.full(len(groups),1/len(groups)),10000)
        matrices.append(w)
        for r in rows:
            r['group']=(s,r['group'])
        pooled.extend(rows)
        sections[s]=dict(total=table(rows,METHODS),change=contrast(groups,'combined',w,'clean'))
    sig=[r for r in pooled if not r['control']]
    def by(key):
        return {str(k):table([r for r in pooled if r['cfg'][key]==k],METHODS) for k in [True,False]}
    report=dict(series=sections,total=table(pooled,METHODS),glove=by('glove'),neighbor=by('neighbor'),
                duration={label:table([r for r in sig if a<=r['cfg']['t90']<b],METHODS) for label,a,b in BINS})
    # El orden de las familias coincide con la concatenación por banco.
    weights=np.column_stack(matrices)
    groups=group_by_scene(pooled)
    report['change']={key:contrast(groups,key,weights,'clean') for key in ('combined','context','transient','always')}
    (out/'Resumen.json').write_text(json.dumps(report,indent=2,allow_nan=False,ensure_ascii=False)+'\n')
    with (out/'Siete-bancos.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['banco','escena','id','variante','camara','guante','vecino','control','T90_s',
                    '27_s','fija_s','28_s','28B_s','28C_s','siempre_s','28D_s','veto_s','estricto_s','doble_s',
                    'coincidencia','indice_destello','peso_asistido','sha256'])
        for r in pooled:
            p,c=r['p'],r['cfg']
            w.writerow([r['bank'],r['group'][1]+1,r['key'],r['variant'],r['camera'],int(c['glove']),int(c['neighbor']),
                        int(r['control']),None if r['control'] else c['t90'],
                        *[p.get(k) for k in (*METHODS,'sharedC','flash','shaftC')],r['hash']])
    print('Por banco',[(s,k['total']['clean']['mae'],k['total']['clean']['hits']) for s,k in sections.items()])
    print('Por método',[(s,p['mae'],p['hits'],p['fp']) for s,p in report['total'].items()])


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:3]))
