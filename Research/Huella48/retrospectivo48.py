"""Separar el análisis de errores de la réplica confirmatoria de 48B."""
import json
from examen48 import SETS,read,ROOT,HERE,load_track,weights,isolated,adjusted
from nucleo48 import validate
from resumen47 import summarize,compare
from examenB48 import check

def review(rows):
    for r in rows:
        p = r['predictions']
        old = p['47']['value']
        e = p['48']['value']
        z = None
        if e and e['branch']=='huella 48':
            z = load_track(ROOT/r['source']/(r['key']+'.npz'))
        b,h = validate(old,z,e,r['diagnostico'],weights())
        p['48B'] = isolated(b,r)
        r['diagB'] = h
    return rows

def report(rows):
    new = [r for r in rows if r['predictions']['48B']['reason']=='huella 48']
    return dict(summary=summarize(rows,'48B'),new=summarize(new,'48B'),
                difference=compare(rows,'48B','47'),
                errors=[dict(mano=r['seed'],variante=r.get('variant',r['group']),indice=r['diagB']['indice'],
                      centro=r['diagB']['apoyo_central'],sensibilidad=r['diagB']['sensibilidad_s'],
                      error_B=r['predictions']['48B']['fp']) for r in rows
                      if r['predictions']['48']['fp'] and not r['predictions']['47']['fp']])

if __name__=='__main__':
    check()
    banks = {k:review(read(k)) for k in SETS}
    reports = {k:report(q) for k,q in {**banks,'total':sum(banks.values(),[])}.items()}
    (HERE/'datos'/'Exploratorio48B.json').write_text(json.dumps(reports,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
    print(reports['total']['summary'])
    print(reports['total']['difference'])
