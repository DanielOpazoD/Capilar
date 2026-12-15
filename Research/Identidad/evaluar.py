"""Comparación de dos salidas congeladas. El motor nunca recibe las etiquetas."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from Research.Cobertura.evaluar import load, require, center_distance, compare, MULTIPLE

NEIGHBORS = MULTIPLE | {'dos_dedos','doble_flash','doble_asimetrico','otro_dedo','vecino_cambia'}
PRESERVED = ('coords','onset','seconds','peak','end','first','x','y','lo','hi','crossings',
             'state','fit','fitLo','fitHi','flags','power','rest','rawLo','rawHi')


def predictions(root,group):
    version='cierre' if group in ('desarrollo','prueba') else 'final'
    if group=='confirmacion':
        version='entrega26'
    paths=[root/'build'/(group+'.csv')]+[root/folder/(group+'.jsonl') for folder in ('antes',version)]
    labels,before,after=map(load,paths)
    require(labels.keys()==before.keys()==after.keys(), 'Identificadores incompatibles')
    if group=='contraste':
        # En este ensayo hay dos escenas por semilla, idénticas salvo por la amplitud.
        pairs={}
        for row in labels.values():
            pair=pairs.setdefault(row['seed'],{})
            require(row['desigual'] not in pair,'Miembro de pareja repetido')
            pair[row['desigual']]={k:v for k,v in row.items() if k not in ('id','desigual')}
            row['registro']='completo'
        require(len(pairs)==48 and all(set(p)=={'0','1'} and p['0']==p['1']
                for p in pairs.values()),'Parejas incompletas o incompatibles')
    else:
        counts={'desarrollo':(150,180,20),'prueba':(600,720,80),
                'replica':(1200,720,80),'historico':(480,720,80),'dirigida':(960,320,0),
                'confirmacion':(600,320,80)}
        # En la prueba dirigida no hay recortes. Counter omite esa clase en los datos.
        expected={k:n for k,n in zip(('completo','control','corte'),counts[group]) if n}
        require(Counter(r['registro'] for r in labels.values())==expected,'Lote incompleto')
        require(len({r['seed'] for r in labels.values()})==len(labels),'Semilla repetida')
    records=[]
    for k,l in labels.items():
        a,b=before[k],after[k]
        hz,release=float(l['fps']),float(l['release'])
        onset=math.ceil(release*hz)/hz
        require(abs(onset-release-(1-float(l['phase']))/hz)<1e-9,'Fase '+k)
        control=l['registro']=='control'
        require((l['expected']=='0')==control==(not l['t90']),'Referencia '+k)
        ref=None if control else float(l['t90'])-(onset-release)
        for v in (a,b):
            require(('seconds' in v)!=('reason' in v),'Registro incompleto '+k)
            if 'seconds' in v:
                require(isinstance(v['point'],bool) and v['point']==(not v['limits']),'Presentación '+k)
                require(0<=v['lo']<=v['seconds']<=v['hi']<math.inf and len(v['coords'])>1,'Rango '+k)
                require(abs(v['end']-v['onset']-v['seconds'])<1e-7,'Reloj '+k)
        if 'seconds' in b:
            require('seconds' in a,'Se reactivó un rechazo '+k)
            require(all(a.get(field)==b.get(field) for field in PRESERVED),'Cambio de medición '+k)
            require(not a['point'] or b['point'],'Se perdió una cifra '+k)
            if b['point'] and not a['point']:
                require(b['context']=='ritmo_concordante' and b['locked'] and
                        a['limits']==['contraste_desigual'] and a['state']=='estable' and
                        not b['sparse'] and not b['rescued'],'Promoción sin respaldo '+k)
        records.append((l,ref,onset,a,b))
    return records,[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]


def control_test(rows):
    # Límite unilateral exacto del aumento por vídeo, incluso si se retirara otro falso positivo.
    n=len(rows)
    require(n>0,'Faltan controles')
    new=sum('seconds' not in a and 'seconds' in b for _,_,_,a,b in rows)
    return dict(total=n,antes=sum('seconds' in a for _,_,_,a,b in rows),
                despues=sum('seconds' in b for _,_,_,a,b in rows),nuevos=new,
                limite_superior_nuevos=1-.05**(1/n) if new==0 else None)


def sensitivity(complete):
    # Solo varía el veto tardío sobre las propuestas que superaron los
    # demás controles. El corte principal queda fijado en 0,10.
    candidates=[(t,b) for _,t,_,a,b in complete if 'hiddenFraction' in b]
    summary={}
    for threshold in (.05,.10,.15):
        values=[(t,b['seconds']-t) for t,b in candidates if b['hiddenFraction']<=threshold]
        summary[str(threshold)]=dict(altas=len(values),
            mae_s=sum(abs(e) for t,e in values)/len(values) if values else None,
            fuera=sum(abs(e)>max(.15,.05*t) for t,e in values))
    return summary


def tracking(rows):
    """Descripción por escenario. El número de vecinos nunca se infiere de la etiqueta al medir."""
    accepted=[b for _,_,_,_,b in rows if 'seconds' in b]
    seen=[r for r in accepted if r['neighbors']>0]
    return dict(total=len(rows),lecturas=len(accepted),algun_vecino_detectado=len(seen),
                vecinos_comprobados=sum(r['checked'] for r in seen),
                enlace_reposo=sum(r['linked'] for r in accepted),
                apoyo_geometrico=sum(r['locked'] for r in accepted),
                rechazos=dict(Counter(r['reason'] for *_,r in rows if 'reason' in r)),
                limites_intervalos=dict(Counter(q for r in accepted for q in r['limits'])))


def point_errors(rows):
    """Separar errores del reloj y del cruce, con los valores visibles y sin redondear."""
    failures=[]
    for label,ref,onset,a,b in rows:
        if not b.get('point'):
            continue
        margin=max(.15,.05*ref)
        visible=float(format(b['seconds'],'.2f'))
        if max(abs(b['seconds']-ref),abs(visible-ref))<=margin:
            continue
        failures.append(dict(id=label['id'],escena=label['scene'],calidad=label['calidad'],
            operador=label['operator'],nueva=not a['point'],referencia_s=ref,margen_s=margin,
            error_inicio_s=b['onset']-onset,error_cruce_s=b['seconds']-ref,
            error_visible_s=visible-ref,error_ajuste_s=b['fit']-ref if 'fit' in b else None,
            error_fin_s=b['end']-onset-ref,referencia_en_banda=b['lo']<=ref<=b['hi'],
            distancia_radios=center_distance(label,b)))
    return failures


def assess(root,group):
    rows,hashes=predictions(root,group)
    complete,controls,cuts=([r for r in rows if r[0]['registro']==tag]
                            for tag in ('completo','control','corte'))
    def multiple(row):
        return row[0]['scene'] in NEIGHBORS
    def promoted(row):
        return row[4].get('point') and not row[3].get('point')
    groups={'completo':complete,'corte':cuts,'control':controls,
            'anteriores':[x for x in complete if x[3].get('point') and x[4].get('point')],
            'nuevas':[x for x in complete if promoted(x)],
            'compartidas':[x for x in complete if 'seconds' in x[3] and 'seconds' in x[4]],
            'varios':[x for x in complete if multiple(x)],'solo':[x for x in complete if not multiple(x)],
            'guante':[x for x in complete if x[0]['operator']!='sin_guante'],
            'sin_guante':[x for x in complete if x[0]['operator']=='sin_guante'],
            'menos_2':[x for x in complete if x[1]<2],
            'de_2_a_5':[x for x in complete if 2<=x[1]<5],
            'desde_5':[x for x in complete if x[1]>=5]}
    for quality in ('minima_compresion','alta','habitual'):
        groups[quality]=[x for x in complete if x[0]['calidad']==quality]
    if group=='confirmacion':
        for stratum in ('general','lateral'):
            sample=[r for r in complete if r[0]['estrato']==stratum]
            require(len(sample)==300,'Estrato incompleto '+stratum)
            groups[stratum]=sample
            groups[stratum+'_nuevas']=[r for r in sample if promoted(r)]
            for name,glove in [('guante',True),('sin_guante',False)]:
                subset=[r for r in sample if (r[0]['operator']!='sin_guante')==glove]
                require(len(subset)==150,'Distribución del operador')
                groups[stratum+'_'+name]=subset
        require(all(multiple(r) for r in groups['lateral']) and
                sum(r[1]>=5 for r in groups['lateral'])==150,'Distribución de casos laterales')
    if group=='dirigida':
        require(len(groups['varios'])==960 and len(groups['desde_5'])==720,'Escenas dirigidas')
        for name,rows_by_time,n in [('lentas',groups['desde_5'],720),
                                    ('rapidas',[x for x in complete if x[1]<5],240)]:
            for look,glove in [('guante',True),('sin_guante',False)]:
                sample=[r for r in rows_by_time if (r[0]['operator']!='sin_guante')==glove]
                require(len(sample)==n//2,'Distribución de guantes')
                groups[name+'_'+look]=sample
                groups[name+'_'+look+'_nuevas']=[r for r in sample if promoted(r)]
    stats={name:compare(r) for name,r in groups.items()}
    for name,subset in groups.items():
        if name=='control':continue
        for idx,version in enumerate(('antes','despues'),3):
            distances=[center_distance(x[0],x[idx]) for x in subset if 'seconds' in x[idx]]
            stats[name][version].update(
                max_radios=max(distances,default=None),fuera_del_sitio=sum(v>1 for v in distances),
                cifras_fuera_visibles=sum(abs(float(format(x[idx]['seconds'],'.2f'))-x[1])>
                    max(.15,.05*x[1]) for x in subset if x[idx].get('point')))
    def change(row):
        l,t,onset,a,b=row
        return dict(id=l['id'],escena=l['scene'],grupo=l['registro'],operador=l['operator'],
                    codigo=b.get('context',b.get('reason')),punto_antes=a['point'],
                    radios=center_distance(l,a),inicio_s=a['onset']-onset,
                    error_s=a['seconds']-t if t is not None else None,
                    margen_s=max(.15,.05*t) if t is not None else None)
    gains=list(map(change,groups['nuevas']))
    lost=[change(row) for row in rows if 'seconds' in row[3] and 'seconds' not in row[4]]
    fp=control_test(controls)
    other=control_test([x for x in controls if multiple(x)])
    old,new=stats['completo']['antes'],stats['completo']['despues']
    gates=dict(mas_cifras=new['cifras']>old['cifras'],
               error_visible=new['mae_cifras_visibles']<=old['mae_cifras_visibles'],
               error_interno=new['mae_cifras']<=old['mae_cifras'],
               margen=new['cifras']-new['cifras_en_margen']<=old['cifras']-old['cifras_en_margen']
                      and new['cifras_fuera_visibles']<=old['cifras_fuera_visibles'],
               no_perder_lecturas=not any(x['grupo']=='completo' and x['radios']<=1 for x in lost),
               sitio=new['fuera_del_sitio']==0 and stats['corte']['despues']['fuera_del_sitio']==0,
               sin_nuevos_fp=fp['nuevos']==other['nuevos']==0,
               sin_promociones_invalidas=not any(promoted(r) for r in controls+cuts))
    extra={}
    if group in ('replica','historico','dirigida','confirmacion'):
        extra['sensibilidad']=sensitivity(complete)
        extra['seguimiento']={k:tracking(groups[k]) for k in ('varios','solo','guante','sin_guante')}
        extra['errores_puntuales']=point_errors(complete)
        require(extra['sensibilidad']['0.1']['altas']==len(gains),'Regla principal incongruente')
    if group=='confirmacion':
        gates['sin_errores_nuevos']=not any(r['nueva'] for r in extra['errores_puntuales'])
        extra['seguimiento'].update({k:tracking(groups[k]) for k in ('general','lateral')})
    if group=='dirigida':
        extra['controles_por_tipo']={}
        for scene,n in [('doble_flash',240),('dos_dedos',80)]:
            sample=[r for r in controls if r[0]['scene']==scene]
            require(len(sample)==n and sum(x[0]['operator']=='sin_guante' for x in sample)==n//2,
                    'Tipo de control dirigido')
            extra['controles_por_tipo'][scene]=control_test(sample)
    return dict(sha256=hashes,grupos=stats,controles=fp,controles_vecinos=other,**extra,
                controles_con_salida=[change(x) for x in controls if 'seconds' in x[4]],
                altas=gains,retiradas=lost,criterios=gates,cumple=all(gates.values()))


def paired(root):
    rows,hashes=predictions(root,'contraste')
    results={}
    for k in ('0','1'):
        sample=[r for r in rows if r[0]['desigual']==k]
        new=[r for r in sample if r[4].get('point') and not r[3].get('point')]
        require(sensitivity(sample)['0.1']['altas']==len(new),'Pares sin respaldo')
        results['uniforme' if k=='0' else 'desigual']=dict(
            total=compare(sample),altas=compare(new),sensibilidad=sensitivity(sample),
            con_vecinos=compare([r for r in sample if r[0]['scene'] in NEIGHBORS]),
            con_guante=compare([r for r in sample if r[0]['operator']!='sin_guante']),
            seguimiento=tracking(sample),
            retiradas=sum('seconds' in r[3] and 'seconds' not in r[4] for r in sample))
    return dict(sha256=hashes,grupos=results)


def regression(root,prepare=False):
    labels=load(root/'build/prueba.csv')
    first=load(root/'cierre/prueba.jsonl')
    original=load(root/'antes/prueba.jsonl')
    expected={k for k,l in labels.items() if l['registro']=='control' or
              first[k].get('point') or first[k].get('context')=='contraste_desigual'}
    if prepare:
        paths=[str(Path('build')/'prueba'/(k+'.mp4')) for k in labels if k in expected]
        (root/'build/comprobar.list').write_text('\n'.join(paths)+'\n')
        return
    test=load(root/'final/comprobar.jsonl')
    require(test.keys()==expected,'Selección de regresión incompleta')
    for k,row in test.items():
        if 'seconds' in original[k]:
            require('seconds' in row and all(row.get(q)==original[k].get(q) for q in PRESERVED),
                    'Deriva en la repetición '+k)
            require(not original[k]['point'] or row['point'],'Se pierde una cifra previa '+k)
        else:require('seconds' not in row,'Positivo nuevo en la repetición '+k)
    require(not test['0874']['point'],'La primera alta dudosa se muestra como cifra')
    return dict(total=len(test),cifras_originales=sum(r.get('point',False) for r in original.values()),
                cifras_conservadas=sum(original[k].get('point',False) and row.get('point',False)
                  for k,row in test.items()),
                controles=sum(labels[k]['registro']=='control' for k in test),
                positivos_controles=sum(labels[k]['registro']=='control' and 'seconds' in r
                  for k,r in test.items()),caso_0874=test['0874']['context'])


if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    if '--seleccionar' in sys.argv[2:]:
        regression(root,prepare=True)
        sys.exit(0)
    out=root/'resultados'
    out.mkdir(exist_ok=True)
    seeds=set()
    for group in ('desarrollo','prueba','replica','contraste','historico','dirigida','confirmacion'):
        if group in ('historico','dirigida','confirmacion') and '--'+group not in sys.argv[2:]:
            continue
        current={v['seed'] for v in load(root/'build'/(group+'.csv')).values()}
        require(not current.intersection(seeds),'Solapamiento de semillas')
        seeds.update(current)
    for group in ('desarrollo','prueba','replica'):
        report=assess(root,group)
        (out/(group+'.json')).write_text(json.dumps(report,sort_keys=True,indent=2,
            ensure_ascii=False,allow_nan=False)+'\n')
        print(group, report['criterios'])
    for filename,check in [('contraste',paired),('regresion',regression)]:
        (out/(filename+'.json')).write_text(json.dumps(check(root),sort_keys=True,indent=2,
            ensure_ascii=False,allow_nan=False)+'\n')
    if '--historico' in sys.argv[2:]:
        history=assess(root,'historico')
        (out/'historico.json').write_text(json.dumps(history,sort_keys=True,indent=2,
            ensure_ascii=False,allow_nan=False)+'\n')
        print('Regresión de 2.1.9',history['controles'])
        require(any(x['id']=='0312' for x in history['retiradas']),'Falta el veto del doble contacto')
        require(history['controles']['nuevos']==0,'Nuevo falso positivo histórico')
    if '--dirigida' in sys.argv[2:]:
        targeted=assess(root,'dirigida')
        (out/'dirigida.json').write_text(json.dumps(targeted,sort_keys=True,indent=2,
            ensure_ascii=False,allow_nan=False)+'\n')
        print('Dirigida',targeted['criterios'],len(targeted['altas']),'cifras adicionales')
        require(targeted['controles']['nuevos']==0,'Nuevo falso positivo en la prueba dirigida')
    if '--confirmacion' in sys.argv[2:]:
        report=assess(root,'confirmacion')
        (out/'confirmacion.json').write_text(json.dumps(report,sort_keys=True,indent=2,
            ensure_ascii=False,allow_nan=False)+'\n')
        print('Confirmación',report['criterios'])
    if not report['cumple']:
        sys.exit('La versión no cumple el plan. Conservar el experimento y reservar una prueba distinta.')
