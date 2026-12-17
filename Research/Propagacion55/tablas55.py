"""Cuadros compactos para revisión local, con la réplica separada de los cinco exámenes."""
import csv,json
from resumen55 import DATA,read
from examen55 import EXAMS

def build():
    main,replica,other = [json.loads((DATA/(k+'.json')).read_text()) for k in ['Resultados','Replica','Controles']]
    with (DATA/'Comparativa.csv').open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f)
        out.writerow(['banco','lector','videos','con_cruce','con_cifra','validas','cobertura_valida_pct','aciertos_error_menor_0.5_s',
          'acierto_sobre_validas_pct','error_absoluto_medio_s','falsos_totales','falsos_en_controles','prematuros','sin_cifra'])
        for k in ('conjunto',*EXAMS,'replica'):
            s = replica if k=='replica' else main[k]
            extra = replica['temporal_extra'] if k=='replica' else other['por_banco'][k]['resumen']['sin']
            for label,v in [('54',s['resumen']['54']),('55',s['resumen']['55']),('55 temporal exploratorio',extra)]:
                out.writerow([k,label,v['n'],v['yes'],v['n']-v['silent'],v['ok'],round(100*v['ok']/v['yes'],3),v['hits'],
                   round(100*v['hits']/v['ok'],3) if v['ok'] else None,v['mae'],v['fp'],v['neg_fp'],v['early'],v['silent']])
    with (DATA/'Falsos-positivos.csv').open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f)
        out.writerow(['banco','mano','toma','tipo','guante','reflejo','ruta','T90_54_s','T90_55_s','emitido_s_desde_retirada',
           'cruce_real_s','adelanto_de_emision_s','reanudacion_s','fraccion_pendiente_programada'])
        for k,rows in read().items():
            for r in rows:
                a,b=[r['predictions'][x] for x in ('54','55')]
                assert a['fp']==b['fp']
                if b['fp']:
                    t = b['value']['at']-r['start']
                    out.writerow([k,r['seed'],r['key'],'prematuro' if b['early'] else 'sin cruce',r['glove'],r['spec'],r['diag']['route'],
                        a['value']['t90'],b['value']['t90'],t,r['T'],r['T']-t if b['early'] else None,
                        r.get('resume') if b['early'] else None,r.get('level')])
if __name__=='__main__':
    build()
