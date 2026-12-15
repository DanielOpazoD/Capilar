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
    paths=[root/'build'/(group+'.csv')]+[root/folder/(group+'.jsonl') for folder in ('antes','cierre')]
    labels,before,after=map(load,paths)
    n={'desarrollo':1,'prueba':4}[group]
    require(labels.keys()==before.keys()==after.keys(), 'Identificadores incompatibles')
    require(Counter(r['registro'] for r in labels.values())==
            dict(completo=150*n,control=180*n,corte=20*n),'Lote incompleto')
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
                require(v['lo']<=v['seconds']<=v['hi'] and len(v['coords'])>1,'Rango '+k)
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
    return dict(sha256=hashes,grupos=stats,controles=fp,controles_vecinos=other,
                controles_con_salida=[change(x) for x in controls if 'seconds' in x[4]],
                altas=gains,retiradas=lost,criterios=gates,cumple=all(gates.values()))


if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    out=root/'resultados'
    out.mkdir(exist_ok=True)
    seeds=set()
    for group in ('desarrollo','prueba'):
        current={v['seed'] for v in load(root/'build'/(group+'.csv')).values()}
        require(not current.intersection(seeds),'Solapamiento de semillas')
        seeds.update(current)
        report=assess(root,group)
        (out/(group+'.json')).write_text(json.dumps(report,sort_keys=True,indent=2,
            ensure_ascii=False,allow_nan=False)+'\n')
        print(group, report['criterios'])
    if not report['cumple']:
        sys.exit('La versión no cumple el plan. Conservar el experimento y reservar una prueba distinta.')
