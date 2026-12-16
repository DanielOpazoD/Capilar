"""Recuento independiente desde CSV. Seis segundos es un tramo de simulación."""
from pathlib import Path
import csv
import json
import sys

METHODS={'clean':'28D_s','combined':'27_s','time29':'29_s','simple':'recalibracion_s','strict29':'estricto_s'}


def audit(rows,reference):
    if not rows or len({r['id'] for r in rows})!=len(rows):
        raise ValueError('CSV vacío o con duplicados')
    for r in rows:
        if (r['control']=='1')!=(not r['t90_referencia_s']):
            raise ValueError('T90 en un control o señal sin referencia')
        if bool(r['28D_s'])!=bool(r['29_s']):
            raise ValueError('La admisión cambió en el CSV')
        if r['29_s']:
            if not float(r['inferior_s'])<=float(r['29_s'])<=float(r['superior_s']):
                raise ValueError('Intervalo mal asignado')
        elif r['superior_s'] or r['inferior_s']:
            raise ValueError('Intervalo en un rechazo')
    out={}
    for key,col in METHODS.items():
        table=reference['total'][key]
        read=[r for r in rows if r[col]]
        controls=[r for r in read if r['control']=='1']
        data=[(float(r['t90_referencia_s']),float(r[col])) for r in read if r['control']=='0']
        err=[abs(v-t) for t,v in data]
        if (len(data),len(controls),sum(v<.5 for v in err))!=(table['read'],table['fp'],table['hits']):
            raise ValueError('No se reproducen los resultados de '+key)
        if abs(sum(err)/len(data)-table['mae'])>.0000051:
            raise ValueError('Error medio discordante')
        out[key]=dict(under6=sum(t<6 for t,v in data),underCalledSlow=sum(t<6<=v for t,v in data),
                      slow=sum(t>=6 for t,v in data),slowCalledSlow=sum(t>=6 and v>=6 for t,v in data),
                      controlsRead=len(controls),controlsCalledSlow=sum(float(r[col])>=6 for r in controls))
    return out


def run(out):
    result={}
    ids=set()
    for csvname,name in [('Mediciones','Resultados'),('DosFases','DosFases'),('InicioComun','InicioComun'),('Sensor','Sensor')]:
        source=json.loads((out/(name+'.json')).read_text())
        with (out/(csvname+'.csv')).open(encoding='utf-8-sig',newline='') as f:
            rows=list(csv.DictReader(f))
        if ids.intersection(r['id'] for r in rows):
            raise ValueError('Identificadores compartidos entre pruebas')
        ids.update(r['id'] for r in rows)
        if name=='Resultados':
            result['total']=audit(rows,source['total'])
            for s in sorted({r['banco'] for r in rows}):
                result[s]=audit([r for r in rows if r['banco']==s],source[s])
        else:
            result[name]=audit(rows,source)
    (out/'Auditoria.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('CSV verificados',len(ids),'videos distintos')


if __name__=='__main__':
    run(Path(sys.argv[1]))
