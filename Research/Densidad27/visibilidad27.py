"""Prueba posterior. Misma luz en la yema y tres intervenciones en la falange."""
from pathlib import Path
import csv
import json
import sys
import joblib
import numpy as np
from evaluar26 import group_by_scene,performance,q,error
from evaluar27 import reference
from testigo27 import CONFIG,SPLIT,TAGS,light,N
import veto27

MODELS=['dual','combined','noShaft','cauto']


def compare(groups):
    result={}
    for model in MODELS:
        valid=[g for g in groups if all(g[k]['p'].get(model) is not None for k in TAGS)]
        totals={}
        if not valid:
            raise ValueError('No se puede estimar el contraste sin admisión conjunta')
        weights=np.random.default_rng(27312).multinomial(
            len(valid),np.full(len(valid),1/len(valid)),10000)
        for tag in TAGS:
            signals=[g[tag] for g in groups]
            controls=[g[tag+'Nulo'] for g in groups]
            changes=[abs(g[tag]['p'][model]-g['local']['p'][model]) for g in valid]
            delta=np.array([error(g[tag],model)-error(g['local'],model) for g in valid])
            ci=np.quantile(weights@delta/len(valid),[.025,.975])
            totals[tag]=dict(pairedErrorChange=round(float(np.mean(delta)),5),
                             ciErrorChange=ci.round(5).tolist(),overall=performance(signals+controls,model),
                             shared=performance([g[tag] for g in valid],model),
                             deltaMedian=q(changes),deltaP90=q(changes,.9))
        result[model]=totals
    result['check']={k:reference([g[k] for g in groups]) for k in TAGS}
    return result


def check(groups):
    if len(groups)!=N:
        raise ValueError('Faltan escenas')
    for g in groups:
        if set(g)!={k+p for k in TAGS for p in ['','Nulo']}:
            raise ValueError('Faltan intervenciones')
        for k,r in g.items():
            if any(g['local'][c]!=r[c] for c in ('cfg','camera','gloss','amount','tint','other','truthXY')):
                raise ValueError('Intervenciones incompatibles')
            for t in [0.,1.,2.5,4.,7.]:
                b,h,f=light(t,r)
                if f!=light(t,g['local'])[2] or b!=(0. if r['control'] else light(t,g['local'])[0]):
                    raise ValueError('Cambios simultáneos en la yema')
                if k.startswith('local') and h!=0. or k.startswith('compartido') and h!=f:
                    raise ValueError('Franja incorrecta')
                if k.startswith('distinto') and t==2.5 and h==f:
                    raise ValueError('Falta contraste entre cinéticas')


def evaluate(z,w,out):
    veto27.SETS[SPLIT]=CONFIG
    try:
        veto27.check(z,w)
        rows,keys,x=veto27.load(z,SPLIT)
    finally:
        del veto27.SETS[SPLIT]
    models,info=joblib.load(z/'fuente.joblib')
    score=dict(zip(keys,veto27.score(models,x),strict=True))
    with (out/'Visibilidad.csv').open('w',newline='',encoding='utf-8-sig') as file:
        writer=csv.writer(file)
        writer.writerow(['escena','variante','id','control','T90_simulado_s','brillo_yema_s','brillo_falange_s',
                         '26C_s','27_s','sin_testigos_nuevos_s','27B_s','sha256'])
        for k,r in rows.items():
            p=r['p']
            p['cauto']=veto27.allowed(p.get('combined'),score.get(k),info['cuts']['cauto'])
            other=None if r['variant'].startswith('local') else (
                r['other'] if r['variant'].startswith('distinto') else r['gloss'])
            writer.writerow([r['group']+1,r['variant'],k,int(r['control']),None if r['control'] else r['cfg']['t90'],
                             r['gloss'],other,*[p.get(m) for m in MODELS],r['hash']])
    groups=group_by_scene(rows.values())
    check(groups)
    report=dict(all=compare(groups),same=compare([g for g in groups if g['local']['matched']]),
                independent=compare([g for g in groups if not g['local']['matched']]))
    (out/'Visibilidad.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print('Visibilidad',[(m,[(k,a['overall']['hits'],a['overall']['fp']) for k,a in report['all'][m].items()])
                         for m in MODELS])


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:4]))
