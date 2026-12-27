"""Evaluación posterior al cierre del motor. No lee material personal."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
from statistics import mean, stdev
import sys

import numpy as np
from scipy.stats import beta

D=Path(sys.argv[1]).resolve()
OUT=D/'resultados'
OUT.mkdir(exist_ok=True)
BANDS=['<1','1–<2','2–<3','3–<5','≥5']
VERSIONS=('2.1.7','2.1.8')

def band(t):
    return BANDS[sum(t>=x for x in (1,2,3,5))]

def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))

def predictions(path):
    with path.open() as stream:
        data=list(map(json.loads,stream))
    rows={r['id']:r for r in data}
    assert len(rows)==len(data)
    return rows

def write(name,rows):
    assert rows
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def ratio(x,n):
    return round(x/n,6) if n else ''

def cp95(x,n):
    if not n:return ''
    return round(float(beta.ppf(.95,x+1,n-x)),6) if x<n else 1.

def ref(label):
    if not int(label['expected']):return None
    return float(label['t90'])-(1-float(label['phase']))/float(label['fps'])

def stats(errors):
    if not errors:return dict(n=0,sesgo_s='',mae_s='',inferior_s='',superior_s='',gt05=0)
    bias=mean(errors)
    radius=1.96*stdev(errors) if len(errors)>1 else None
    return dict(n=len(errors),sesgo_s=round(bias,5),mae_s=round(mean(map(abs,errors)),5),
                inferior_s='' if radius is None else round(bias-radius,5),
                superior_s='' if radius is None else round(bias+radius,5),
                gt05=sum(abs(v)>.5 for v in errors))

def verify(a,b):
    # Nunca aparece un alta nueva ni cambia el cruce original.
    if 'seconds' not in a:
        assert a==b
    elif 'seconds' not in b:
        assert b['reason'].startswith('El cambio de color y su ritmo')
    else:
        for k in ('seconds','onset','peak','end','coords','crossings','state','lo','hi','fit','fitLo','fitHi'):
            assert a.get(k)==b.get(k),(k,a['id'])
        assert not b['point'] or a['point']
        if b['point']:assert not b['sparse'] and b['optical']<=.15
        if 'comparison' in b:assert a['comparison']==b['comparison']
        if b['follow']=='cambio_con_ventana':assert b['votes']==4 and not b['point']
        if b['sparse'] or b['spatial']=='desigual':assert 'comparison' not in b and not b['point']

def load(group):
    labels=read(D/'build'/(group+'.csv'))
    current=predictions(D/'nuevo'/(group+'.jsonl'))
    before=None if group=='pareado' else predictions(D/'antes'/(group+'.jsonl'))
    assert len(current)==len(labels)==len({r['id']for r in labels})
    if before is not None:assert set(before)==set(current)
    result=[]
    per_scene=defaultdict(list)
    for label in labels:
        key=label['id']
        a=before[key] if before is not None else None
        b=current[key]
        if a is not None:verify(a,b)
        if label['registro']=='completo':
            per_scene[label['seed']].append(label)
            assert float(label['grabado'])>=3*float(label['t90'])
        result.append((label,ref(label),a,b))
    for arr in per_scene.values():
        assert len(arr)==len({r['t90'] for r in arr})==10
        assert all(len({r[k] for r in arr})==1 for k in arr[0] if k not in ('id','t90'))
    return result

def selected(rows,name):
    return [r for r in rows if r[0]['registro']==name]

def runs(rows):
    for index,version in enumerate(VERSIONS,2):
        if rows and rows[0][index] is not None:
            yield version,[(r[0],r[1],r[index]) for r in rows]

def summary(rows):
    valid=[r for r in rows if 'seconds' in r[2]]
    point=[r for r in valid if r[2]['point']]
    errors=[a['seconds']-t for _,t,a in valid if t is not None]
    return dict(total=len(rows),lecturas=len(valid),rechazos=len(rows)-len(valid),
                cobertura=ratio(len(valid),len(rows)),puntuales=len(point),
                puntuales_fuera=sum(abs(a['seconds']-t)>max(.15,.05*t) for _,t,a in point if t is not None),
                intervalos_cubren=sum(a['lo']<=t<=a['hi'] for _,t,a in valid if t is not None),
                selecciones=sum('comparison'in a for _,_,a in valid),
                asimetria_rechazo=sum(a.get('reason','').startswith('El cambio de color y su ritmo') for _,_,a in rows),
                asimetria_aviso=sum(a.get('spatial')=='desigual' for _,_,a in valid),
                repeticion=sum(bool(a.get('sparse')) for _,_,a in valid),
                cambio_ventana=sum(a.get('follow')=='cambio_con_ventana' for _,_,a in valid),
                **stats(errors))

def classification(rows,threshold,source):
    counts=Counter()
    for _,t,a in rows:
        actual=t>=threshold
        counts['lentos' if actual else 'rapidos']+=1
        decision=None
        if 'seconds'in a:
            if source=='cruce_interno' or (source=='puntual' and a['point']):
                decision=a['seconds']>=threshold
            if source=='intervalo':
                if a['lo']>=threshold:decision=True
                elif a['hi']<threshold:decision=False
        name=('vp' if decision else 'fn') if actual else ('fp' if decision else 'vn')
        if decision is None:name='sin_lentos' if actual else 'sin_rapidos'
        counts[name]+=1
    c=counts
    return dict(corte_s=threshold,criterio=source,
                **{k:c[k] for k in ('lentos','rapidos','vp','fn','vn','fp','sin_lentos','sin_rapidos')},
                sensibilidad_clasificados=ratio(c['vp'],c['vp']+c['fn']),
                especificidad_clasificados=ratio(c['vn'],c['vn']+c['fp']),
                lentos_identificados_total=ratio(c['vp'],c['lentos']),
                rapidos_identificados_total=ratio(c['vn'],c['rapidos']))

def bootstrap(rows):
    by_seed=defaultdict(list)
    for seed,error in rows:by_seed[seed].append(error)
    if not rows:return dict(escenas=0,delta_escena_s='',p025_s='',p975_s='')
    r=np.random.default_rng(343571)
    values=np.array([mean(e) for e in by_seed.values()])
    a=r.choice(values,size=(10000,len(values))).mean(axis=1)
    return dict(escenas=len(values),delta_escena_s=round(float(values.mean()),5),
                p025_s=round(float(np.quantile(a,.025)),5),p975_s=round(float(np.quantile(a,.975)),5))

def compare_encoding(first,second,name,out):
    def within(g,index):
        return sum(r[1] is not None and 'seconds' in r[index] and
                   abs(r[index]['seconds']-r[1])<=max(.15,.05*r[1]) for r in g)
    original={r[0]['id']:r for r in first}
    for version,records in runs(second):
        pairs=[]
        for label,t,b in records:
            r=original[label['id']]
            assert r[0]==label and r[1]==t
            pairs.append((label,t,r[2+VERSIONS.index(version)],b))
        assert len(pairs)==len(second)
        for typ in ('completo','corte','control','asimetria'):
            for tr in ['todos']+(BANDS if typ=='completo' else []):
                group=[v for v in selected(pairs,typ) if tr=='todos' or band(v[1])==tr]
                common=[v for v in group if 'seconds' in v[2] and 'seconds'in v[3] and v[1] is not None]
                delta=[(r['seed'],abs(b['seconds']-t)-abs(a['seconds']-t)) for r,t,a,b in common]
                out.append(dict(lote=name,version=version,registro=typ,tramo=tr,total=len(group),
                   habitual=sum('seconds'in v[2]for v in group),detalle=sum('seconds'in v[3]for v in group),
                   puntuales_habitual=sum(bool(v[2].get('point'))for v in group),
                   puntuales_detalle=sum(bool(v[3].get('point'))for v in group),
                   nuevas=sum('seconds'not in v[2] and 'seconds'in v[3]for v in group),
                   perdidas=sum('seconds'in v[2] and 'seconds'not in v[3]for v in group),
                   dentro_habitual=within(group,2),dentro_detalle=within(group,3),
                   mae_todas_habitual_s=stats([a['seconds']-t for _,t,a,b in group
                                              if t is not None and 'seconds' in a])['mae_s'],
                   mae_todas_detalle_s=stats([b['seconds']-t for _,t,a,b in group
                                             if t is not None and 'seconds' in b])['mae_s'],
                   mae_nuevas_s=stats([b['seconds']-t for _,t,a,b in group if t is not None
                                      and 'seconds' not in a and 'seconds' in b])['mae_s'],
                   mae_perdidas_s=stats([a['seconds']-t for _,t,a,b in group if t is not None
                                        and 'seconds' in a and 'seconds' not in b])['mae_s'],
                   pares=len(common),
                   mae_habitual_s=stats([v[2]['seconds']-v[1]for v in common])['mae_s'],
                   mae_detalle_s=stats([v[3]['seconds']-v[1]for v in common])['mae_s'],**bootstrap(delta)))

def changes(first,second):
    index={v[0]['id']:v[3] for v in selected(first,'completo')}
    reasons=Counter()
    for label,t,old,b in selected(second,'completo'):
        a=index[label['id']]
        if 'seconds' not in a and 'seconds' in b:reasons['nueva',a['reason']]+=1
        if 'seconds' in a and 'seconds' not in b:reasons['perdida',b['reason']]+=1
    return [dict(tipo=status,motivo=msg,n=n) for (status,msg),n in reasons.most_common()]

def videos():
    allgroups={name:load(name) for name in ('desarrollo','detalle','prueba','pareado')}
    assert not {r[0]['seed']for r in allgroups['desarrollo']}&{r[0]['seed']for r in allgroups['prueba']}
    metrics=[];limits=[];risk=[];reasons=[];controls=[];encoding=[];contexts=[]
    for name,rows in allgroups.items():
        full=selected(rows,'completo')
        for typ in ('completo','corte','control','asimetria'):
            for version,group in runs(selected(rows,typ)):
                metrics.append(dict(lote=name,version=version,registro=typ,tramo='todos',**summary(group)))
                if typ=='completo':
                    for tr in BANDS:
                        subset=[v for v in group if band(v[1])==tr]
                        metrics.append(dict(lote=name,version=version,registro=typ,tramo=tr,**summary(subset)))
                        why=Counter(a['reason'] for _,_,a in subset if 'reason' in a)
                        for reason,n in why.most_common():
                            reasons.append(dict(lote=name,version=version,tramo=tr,motivo=reason,n=n))
        for version,neg in runs([r for r in rows if r[1] is None]):
            assert len(neg)==len({r['seed']for r,t,a in neg})
            for typ in ('todos','control','asimetria'):
                items=[v for v in neg if typ=='todos' or v[0]['registro']==typ]
                n=sum('seconds'in a for _,_,a in items)
                controls.append(dict(lote=name,version=version,grupo=typ,n=len(items),fp=n,
                        puntuales=sum(bool(a.get('point'))for _,_,a in items),
                        tasa=ratio(n,len(items)),superior95=cp95(n,len(items))))
        for version,group in runs(full):
            for key in ('familia','luz','operator','scene','debil','parches'):
                for label in sorted({v[0][key] for v in group}):
                    subset=[v for v in group if v[0][key]==label]
                    contexts.append(dict(lote=name,version=version,variable=key,nivel=label,**summary(subset)))
            for threshold in (2,3):
                for key in ('cruce_interno','intervalo','puntual'):
                    limits.append(dict(lote=name,version=version,**classification(group,threshold,key)))
            for family in ('todas','simple','mixta','potencia'):
                sub=[r for r in group if family=='todas' or r[0]['familia']==family]
                for route,key in [('lectura','seconds'),('libre','fit'),('fija','anchor'),
                                  ('seleccion','comparison'),('cruce_en_seleccion','seconds'),
                                  ('libre_en_seleccion','fit'),('puntual','seconds')]:
                    measures=[(l,t,a) for l,t,a in sub if key in a and
                              ('en_seleccion' not in route or 'comparison'in a) and
                              (route!='puntual' or a['point'])]
                    diffs=[(l['seed'],abs(a[key]-t)-abs(a['seconds']-t)) for l,t,a in measures]
                    risk.append(dict(lote=name,version=version,familia=family,ruta=route,total=len(sub),
                        cobertura=ratio(len(measures),len(sub)),
                        **stats([a[key]-t for _,t,a in measures]),**bootstrap(diffs)))
    write('cambios',changes(allgroups['prueba'],allgroups['pareado']))
    compare_encoding(allgroups['desarrollo'],allgroups['detalle'],'desarrollo',encoding)
    compare_encoding(allgroups['prueba'],allgroups['pareado'],'prueba',encoding)
    for name,rows in [('tramos',metrics),('cortes',limits),('controles',controls),('motivos',reasons),
                      ('riesgo',risk),('codificacion',encoding),('contextos',contexts)]:write(name,rows)

def signals():
    out=[]
    for variant in ('cuatro','tres','menor','mayor'):
        source=read(D/'laboratorio'/(variant+'.csv'))
        assert len(source)==7200
        for fam in ('simple','mixta','potencia'):
            for light in ('todas','fija','deriva'):
                rows=[r for r in source if r['familia']==fam and (light=='todas' or r['luz']==light)]
                ok=[r for r in rows if r['cruce']]
                assessed=[r for r in ok if r['incremento']]
                def warned(r):return r['estado']=='cambio_con_ventana'
                def err(r):return float(r['objetivo'])-float(r['cruce'])
                warnings=[err(r) for r in ok if warned(r)]
                bad=[r for r in ok if err(r)>=.30]
                good=[r for r in ok if err(r)<.30]
                tp=sum(map(warned,bad));fp=sum(map(warned,good))
                lower,upper=(beta.ppf(.025,len(warnings),len(ok)-len(warnings)+1) if warnings else 0,
                             beta.ppf(.975,len(warnings)+1,len(ok)-len(warnings)) if len(warnings)<len(ok) else 1)
                out.append(dict(variante=variant,familia=fam,luz=light,total=len(rows),cruces=len(ok),
                    evaluables=len(assessed),sin_comprobar=len(ok)-len(assessed),
                    control_variable=sum(r['estado']=='control_variable' for r in ok),
                    avisos=len(warnings),tasa=ratio(len(warnings),len(ok)),
                    tasa_evaluables=ratio(len(warnings),len(assessed)),
                    superior95=cp95(len(warnings),len(ok)),ic025=round(float(lower),6),ic975=round(float(upper),6),
                    subestima_030=len(bad),detecta_030=tp,sensibilidad=ratio(tp,len(bad)),
                    aviso_015_030=sum(.15<=e<.30 for e in warnings),
                    aviso_menor_015=sum(0<e<.15 for e in warnings),
                    aviso_sin_subestimar=sum(e<=0 for e in warnings),
                    aciertos_sin_error=sum(not warned(r) and err(r)<.30 for r in assessed),
                    especificidad_evaluables=ratio(sum(not warned(r) and err(r)<.30 for r in assessed),
                                                  sum(err(r)<.30 for r in assessed)),
                    avisos_menor_030=fp))
    write('senales',out)

def history():
    # Solo casos ya aceptados. El veto nuevo está después de la selección única.
    out=[]
    for group in ('banco8','sala8','campo8','adversos','grabacion','confirmacion','cortes','banco9','contextos'):
        new=group in ('banco9','contextos')
        origin=D/'historico'/'datos'
        before=predictions(origin/(group+'.jsonl'))
        after=predictions(D/'nuevo'/(group+'.jsonl'))
        labels=read(origin/(group+'.csv'))
        assert set(after)=={k for k,x in before.items() if 'seconds'in x}
        assert len(labels)==len(before)
        for positive in (1,0):
            part=[v for v in labels if int(v['expected'])==positive]
            keep=[v['id'] for v in part if v['id']in after]
            for key in keep:verify(before[key],after[key])
            out.append(dict(serie='2.1.7' if new else '2.1.6',lote=group,maniobra=positive,
                            candidatos=len(part),lecturas_antes=len(keep),
                            lecturas_despues=sum('seconds'in after[k]for k in keep),
                            puntuales_antes=sum(before[k]['point']for k in keep),
                            puntuales_despues=sum(bool(after[k].get('point'))for k in keep),
                            seleccion_antes=sum('comparison'in before[k]for k in keep),
                            seleccion_despues=sum('comparison'in after[k]for k in keep),
                            aviso_asimetria=sum(after[k].get('spatial')=='desigual' for k in keep),
                            repeticion=sum(bool(after[k].get('sparse'))for k in keep),
                            cambio_ventana=sum(after[k].get('follow')=='cambio_con_ventana' for k in keep)))
    write('historico',out)

if __name__=='__main__':
    signals()
    videos()
    if (D/'historico/datos').is_dir():history()
