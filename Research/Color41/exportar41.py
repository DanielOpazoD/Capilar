"""Un renglón por archivo, incluyendo las abstenciones y los cierres prematuros."""
import csv
from informe41 import read,OUT


def build():
    rows = {}
    def measurement(e):
        if e['false']:
            return 'cierre falso'
        if not e['value']:
            return 'sin cifra'
        return 'válida'
    for suffix in ('','S','C'):
        for e in read('cierres'+suffix):
            arm = e['arm']
            if suffix and arm in ('39C','40C'):
                continue
            r = rows.setdefault(e['key'],dict(video=e['key'],mano=e['group'],escena=e['kind'],
                         tiempo_real_s=e['T'] or None,retirada_real_s=e['start'],guante=int(e['glove']),
                         dedos=e['fingers'],curva_alternativa=int(e['alternate'] and e['T']>0)))
            v = e['value']
            error = abs(e['T']-v['t90']) if v and not e['false'] else None
            r[arm+'_estado'] = measurement(e)
            r[arm+'_t90_s'] = v['t90'] if v else None
            r[arm+'_confirma_s'] = v['at'] if v else None
            r[arm+'_error_absoluto_s'] = error
            r[arm+'_acierto'] = int(error<.5) if error is not None else None
            if arm=='41C':
                r['41C_retirada_s'] = v['onset'] if v else None
                r['41C_semianchura_s'] = v['interval'] if v else None
                for col,tag in [('observado','observed'),('recuperado','limit'),('semianchura','radius')]:
                    r['41C_color_'+col+'_lnGR'] = v['color'][tag] if v else None
    return list(rows.values())


if __name__=='__main__':
    rows = build()
    assert len(rows)==528 and sum(v['41C_acierto'] or 0 for v in rows)==21
    with (OUT/'Mediciones41.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys(),delimiter=';')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:format(v,'.8f').replace('.',',') if isinstance(v,float) else v for k,v in row.items()})
