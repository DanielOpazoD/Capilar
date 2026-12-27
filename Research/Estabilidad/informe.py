"""Informe local, sin rutas de vídeo, servicios ni bibliotecas externas."""
from pathlib import Path
from statistics import mean
import csv
import json
import sys

root=Path(__file__).resolve().parent
def read(key):
    with (root/'resultados'/(key+'.csv')).open() as f:
        return list(csv.DictReader(f))

def decimal(value):
    return f'{float(value):.3f}'.replace('.',',') if value!='' else '—'

def summary():
    rows=read('comparacion')[:2]+read('confirmacion')[:1]+read('cortes')+read('grabacion')
    lines=[]
    for label,r in zip(['Serie 8','Dos componentes','Mezclas variables','Cortes independientes','Registro breve','Guía de grabación','Controles de la guía'],rows):
        level='—' if r['pares']=='0' else r['pares']
        values=[label,r['maniobras'],r['antes'],r['ahora'],r['puntuales'],r['controles'],
                r['fp_antes']+' → '+r['fp_ahora'],level,decimal(r['cruce_pares_s']),decimal(r['ajuste_pares_s'])]
        lines.append('<tr>'+''.join('<td>'+v+'</td>' for v in values)+'</tr>')
    return '\n'.join(lines)

def lab():
    rows=read('laboratorio')
    values=[]
    for shape in (1,.85,1.7):
        for noise in (0,.02):
            for t in (1,2,3,5):
                for span in (1,1.5,2,3):
                    selected=[r for r in rows if [float(r[k]) for k in ('forma','ruido','real_s','registro_en_T')]==[shape,noise,t,span]]
                    assert len(selected)==(12 if noise else 1)
                    def series(key):
                        a=[float(r[key]) for r in selected if r[key]]
                        return round(mean(a),4) if a else None
                    values.append([shape,noise,t,span,series('cruce_s'),series('ajuste_s'),
                                   sum(r['estado']=='estable' for r in selected),
                                   sum(r['estado']=='rechazo' for r in selected),len(selected),
                                   sum(r['fuera_tolerancia']=='1' for r in selected),
                                   sum(r['puntual_fuera']=='1' for r in selected)])
    return values

page=(root/'plantilla.html').read_text().replace('@@TABLA@@',summary()).replace('@@DATOS@@',json.dumps(lab(),allow_nan=False))
Path(sys.argv[1]).write_text(page)
